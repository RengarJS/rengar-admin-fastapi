# Rengar Admin Python 后台管理系统

基于 FastAPI 和 SQLAlchemy 构建的现代化后台管理系统，适用于快速搭建具备权限控制、用户管理等功能的企业级应用。本项目是 [Rengar Admin](https://github.com/RengarJS/rengar-admin) 前端项目的配套后端服务。

## 🌟 项目特点

- 基于 FastAPI 构建，高性能异步框架
- 使用 SQLAlchemy + SQLModel 进行数据库操作
- 完整的 RBAC（基于角色的访问控制）权限管理系统
- JWT Token 认证机制
- Redis 缓存支持
- Docker 容器化部署支持
- Alembic 数据库迁移管理
- 图形验证码功能
- 多环境配置支持（开发/测试/生产）

## 🛠 技术栈

- **后端框架**: [FastAPI](https://fastapi.tiangolo.com/) v0.121.2
- **数据库**: MySQL 8.0 + [SQLModel](https://sqlmodel.tiangolo.com/) v0.0.27
- **数据库迁移**: [Alembic](https://alembic.sqlalchemy.org/) v1.17.2
- **缓存**: Redis 7
- **数据校验**: [Pydantic](https://docs.pydantic.dev/) v2.12.4
- **安全**: Passlib + Bcrypt + PyJWT
- **包管理**: uv
- **部署**: Docker

## 📦 环境要求

- Python 3.13
- Docker (推荐方式)
- 已有 MySQL 服务
- 已有 Redis 服务

## 💻 本地运行详解

以下是在本地环境中运行和开发项目的详细步骤：

### 1. 依赖管理工具

本项目使用 [uv](https://docs.astral.sh/uv/) 作为依赖管理工具。uv 负责管理 Python 环境和锁定依赖。

#### 安装 uv

```bash
# 使用 pip 安装
curl -LsSf https://astral.sh/uv/install.sh | sh

# 或者使用其他方式安装，详见官方文档
```

#### 安装项目依赖

```bash
# 克隆项目
git clone https://github.com/RengarJS/rengar-admin-python.git
cd rengar-admin-python

# 安装项目依赖
uv sync --locked
```

### 2. 环境配置

项目支持三种环境：开发(dev)、测试(test)、生产(prod)。每种环境使用对应的配置文件：

```bash
# 复制开发环境配置文件
cp env/.env.example env/.env.dev

# 根据实际情况修改配置
vim env/.env.dev
```

配置文件字段说明：

| 字段 | 说明 |
|------|------|
| `DB_HOST` | 数据库主机地址 |
| `DB_PORT` | 数据库端口 |
| `DB_USERNAME` | 数据库用户名 |
| `DB_PASSWORD` | 数据库密码 |
| `DB_DATABASE` | 数据库名 |
| `REDIS_HOST` | Redis 主机地址 |
| `REDIS_PORT` | Redis 端口 |
| `REDIS_PASSWORD` | Redis 密码 |
| `TOKEN_SECRET_KEY` | JWT Token 密钥 |
| `TOKEN_ALGORITHM` | Token 加密算法 |
| `TOKEN_EXPIRE_MINUTES` | Token 过期时间（分钟） |

### 3. 启动依赖服务

在本地运行时，请先启动已有的 MySQL 和 Redis，并在 `env/.env.dev` 中配置连接地址。部署脚本不会创建数据库服务。

### 4. 数据库迁移

项目使用 Alembic 进行数据库迁移管理，首次运行需要创建表结构：

```bash
# 运行数据库迁移，创建表结构
uv run alembic upgrade head
```

### 5. 初始化数据

首次运行项目前，需要初始化基础数据。以下命令使用开发环境（生产环境请改为 `env=prod`）：

> 注意：`sync_data` 会执行 `sql/rengar_admin.sql`（包含建表与菜单、权限、角色、管理员等初始数据，且会先删除同名表），请在空库或确认可覆盖数据时执行。

```bash
# 执行 sql/rengar_admin.sql 同步表结构与初始数据
env=dev uv run sync_data

# 增量同步受 check_permission 保护的接口权限（不删表、保留原 ID 与启停状态）
env=dev uv run sync_permission

# （可选）单独创建默认管理员账户（用户名: admin, 密码: admin2025）
env=dev uv run sync_user
```

### 6. 运行项目

项目提供了多种运行环境的命令：

```bash
# 启动开发服务器（开发环境）
uv run dev

# 启动测试服务器（测试环境）
uv run test

# 启动生产服务器（生产环境）
uv run prod
```

默认情况下，开发服务器会在 `http://127.0.0.1:8000` 启动。

### 7. 访问 API 文档

项目提供了自动生成的 API 文档：

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 🚀 Docker 部署

运行 `uv run publish`，选择版本后在本机构建 `linux/amd64` 镜像，通过 SSH 传到服务器，再替换应用容器。服务器不需要构建代码，也不会创建 MySQL 或 Redis 容器。首次部署前需准备：

- 本机安装并启动 Docker、Buildx 和 SSH 客户端；服务器安装 Docker。
- 服务器的 MySQL、Redis 容器分别名为 `mysql8` 和 `redis`，已运行并加入 `shared-services` 网络。
- 服务器 `/opt/rengar-admin-python/env/.env.prod` 已填写实际数据库与 Redis 连接信息，以及独立的随机 Token 密钥。参考 `env/.env.example`，并执行 `chmod 600 /opt/rengar-admin-python/env/.env.prod`。
- MySQL 中已存在配置指定的数据库及授权账号；Redis 示例使用逻辑数据库 1，使用前请确认其未被其他项目使用。

首次准备共享网络：

```bash
docker network create shared-services
docker network connect shared-services mysql8
docker network connect shared-services redis
```

已有服务器的旧配置位于 `/opt/rengar-admin-python/.env.prod` 时，部署脚本仍会使用旧路径；可以在服务器上创建 `env/` 后将其移动到新路径。

在本地 `env/.env.prod` 中设置 `DEPLOY_SSH_HOST`、`DEPLOY_SSH_USER`、`DEPLOY_SSH_PORT` 和 `DEPLOY_SSH_PASSWORD`；文件被 Git 忽略，密码不会打进镜像。然后在项目根目录执行：

```bash
uv run publish
```

按提示选择补丁、次版本或主版本。发布前要求工作区干净，并检查本地和远程不存在同名标签。部署成功后，若版本有变化，脚本会提交版本文件，然后创建附注标签 `vX.Y.Z` 并推送到当前分支的远程仓库（未配置时使用 `origin`）。只推送标签，不自动推送分支。部署失败时会恢复本地版本文件；如果部署成功但 Git 操作失败，服务保持已部署状态，请根据提示检查 Git 并手动完成。

脚本不会覆盖服务器上的 `env/.env.prod`；更换密码或密钥时需单独更新服务器配置。脚本会检查应用、MySQL 和 Redis 的连接，启动或检查失败时尝试恢复原应用容器。查看服务器状态与日志：

```bash
docker ps --filter name=rengar-admin-python
docker logs -f rengar-admin-python
```

首次使用空数据库时，在确认连接配置后按需执行以下命令：

```bash
# 方式一：执行 sql/rengar_admin.sql 同步表结构与基础数据（推荐空库使用）
docker exec rengar-admin-python python -m app.init.sync_data

# 方式二：通过 Alembic 迁移建表并初始化默认管理员账号
docker exec rengar-admin-python alembic upgrade head
docker exec rengar-admin-python python -m app.init.sync_user
```

如果数据库已有业务表但没有 Alembic 版本记录，不要直接执行迁移；应先备份并核对结构、建立迁移基线。脚本不会自动迁移数据库或初始化账号。

## 🧪 常用命令

```bash
# 启动开发服务器
uv run dev

# 启动测试服务器
uv run test

# 启动生产服务器
uv run prod

# 执行 sql/rengar_admin.sql 同步表结构与初始数据
env=dev uv run sync_data

# 增量同步接口权限（按 method + path 幂等更新）
env=dev uv run sync_permission

# 创建默认管理员账户
env=dev uv run sync_user

# 数据库迁移
alembic upgrade head
```

## 👤 默认账户

系统提供了一个默认的管理员账户，用于初始登录：

- 用户名：`admin`
- 密码：`admin2025`

> 请注意：在生产环境中请务必更改默认密码！

## 📁 项目结构

```
rengar-admin-python/
├── alembic/                 # 数据库迁移文件
├── app/                     # 应用核心代码
│   ├── controllers/         # 控制器层（路由处理）
│   ├── core/               # 核心配置和常量
│   ├── deps/               # 依赖项
│   ├── init/               # 初始化脚本
│   ├── middleware/         # 中间件
│   ├── models/             # 数据模型
│   ├── schemas/            # 数据验证模型
│   ├── services/           # 业务逻辑层
│   ├── utils/              # 工具函数
│   └── main.py             # 应用入口
├── mysql/                  # MySQL 配置
├── redis/                  # Redis 配置
├── sql/                    # 初始化 SQL 脚本（rengar_admin.sql）
├── env/                    # 各环境配置（仅模板提交 Git）
│   ├── .env.example        # 环境配置模板
│   ├── .env.dev            # 开发环境配置
│   ├── .env.test           # 测试环境配置
│   └── .env.prod           # 生产环境配置
├── deploy.sh               # 传输镜像并部署到服务器
├── tool/publish.py         # 选择版本并发版
├── uv.lock                 # uv 锁定依赖
├── Dockerfile              # Docker 镜像配置
├── alembic.ini             # Alembic 配置
└── pyproject.toml          # 项目配置和依赖
```

## 🛡 安全说明

1. 所有敏感信息通过环境变量管理
2. 密码使用 Bcrypt 加密存储
3. JWT Token 进行身份认证
4. 权限控制精确到接口级别

## 📄 许可证

本项目基于 MIT 许可证开源，详情请查看 LICENSE 文件。