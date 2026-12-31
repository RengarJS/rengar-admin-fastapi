#!/usr/bin/env bash
set -Eeuo pipefail

# 用法: ./deploy/deploy.sh root@服务器IP SSH端口 版本
if [[ $# -ne 3 || ! "$1" =~ ^[a-zA-Z0-9_.-]+@[a-zA-Z0-9_.-]+$ || ! "$2" =~ ^[0-9]+$ || ! "$3" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "用法: $0 用户名@服务器地址 SSH端口 版本" >&2
  exit 2
fi
TARGET=$1
PORT=$2
ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
IMAGE="rengar-admin-python:$3"
SSH_OPTS=(-p "$PORT" -o StrictHostKeyChecking=accept-new)

command -v docker >/dev/null || { echo '请先安装 Docker。' >&2; exit 1; }
command -v ssh >/dev/null || { echo '请先安装 SSH 客户端。' >&2; exit 1; }

echo '检查服务器生产配置和依赖服务...'
ssh "${SSH_OPTS[@]}" "$TARGET" 'bash -s' <<'REMOTE'
set -euo pipefail
if [[ ! -r /opt/rengar-admin-python/env/.env.prod && ! -r /opt/rengar-admin-python/.env.prod ]]; then
  echo '缺少 /opt/rengar-admin-python/env/.env.prod' >&2
  exit 1
fi
docker network inspect shared-services >/dev/null || { echo '缺少 shared-services 网络' >&2; exit 1; }
for service in mysql8 redis; do
  [[ $(docker inspect -f '{{.State.Running}}' "$service") == true ]] || { echo "$service 未运行" >&2; exit 1; }
  [[ $(docker inspect -f '{{if index .NetworkSettings.Networks "shared-services"}}yes{{end}}' "$service") == yes ]] || { echo "$service 未加入 shared-services 网络" >&2; exit 1; }
done
REMOTE

echo "在本机构建 amd64 镜像: $IMAGE"
docker buildx build --platform linux/amd64 --load -f "$ROOT_DIR/deploy/Dockerfile" -t "$IMAGE" "$ROOT_DIR"

echo '传输镜像到服务器...'
docker save "$IMAGE" | gzip -1 | ssh "${SSH_OPTS[@]}" "$TARGET" 'gunzip | docker load'

echo '更新应用容器...'
ssh "${SSH_OPTS[@]}" "$TARGET" "bash -s -- '$IMAGE'" <<'REMOTE'
set -Eeuo pipefail
image=$1
name=rengar-admin-python
backup=rengar-admin-python-deploy-backup
config=/opt/rengar-admin-python/env/.env.prod
# 兼容已有服务器；迁移到 env/ 后优先使用新路径。
if [[ ! -r "$config" ]]; then config=/opt/rengar-admin-python/.env.prod; fi
had_previous=false

if docker container inspect "$backup" >/dev/null 2>&1; then
  echo "容器 $backup 已存在，请先检查并处理后再部署。" >&2
  exit 1
fi
if docker container inspect "$name" >/dev/null 2>&1; then
  docker stop "$name" >/dev/null
  docker rename "$name" "$backup"
  had_previous=true
fi
rollback() {
  echo '部署失败，尝试恢复原应用容器。' >&2
  docker rm -f "$name" >/dev/null 2>&1 || true
  if [[ $had_previous == true ]]; then
    docker rename "$backup" "$name" && docker start "$name" >/dev/null || echo '恢复失败，请检查保留的容器。' >&2
  fi
}
trap rollback ERR

docker run -d --name "$name" --restart unless-stopped \
  --network shared-services --env-file "$config" -e env=prod \
  -p 8000:8000 "$image" >/dev/null

healthy=false
for attempt in {1..30}; do
  if ! [[ $(docker inspect -f '{{.State.Running}}' "$name") == true ]]; then break; fi
  if docker exec "$name" python -c 'import urllib.request; urllib.request.urlopen("http://127.0.0.1:8000/docs", timeout=2).close()' >/dev/null 2>&1; then
    healthy=true
    break
  fi
  sleep 1
done
[[ $healthy == true ]] || { docker logs --tail 40 "$name" >&2; false; }
# 检查数据库与缓存连接，不执行迁移或初始化。
docker exec "$name" python -c 'from sqlalchemy import text; from app.core.db import engine; from app.core.redis import redis_client; c = engine.connect(); c.execute(text("SELECT 1")); c.close(); assert redis_client.is_connected(), "Redis 连接失败"'
trap - ERR
if [[ $had_previous == true ]]; then docker rm "$backup" >/dev/null; fi
echo '部署完成，应用及数据库连接检查通过。'
REMOTE
