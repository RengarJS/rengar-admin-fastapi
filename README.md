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
- **包管理**: PDM
- **部署**: Docker & Docker Compose

## 📦 环境要求

- Python 3.13
- Docker & Docker Compose (推荐方式)
- 已有 MySQL 服务
- 已有 Redis 服务

## 💻 本地运行详解

以下是在本地环境中运行和开发项目的详细步骤：

### 1. 依赖管理工具

本项目使用 [PDM](https://pdm.fming.dev/) 作为依赖管理工具。PDM 是一个现代的 Python 包管理器，支持最新的 PEP 标准。

#### 安装 PDM

```bash
# 使用 pip 安装
pip install pdm

# 或者使用其他方式安装，详见官方文档
```

#### 安装项目依赖

```bash
# 克隆项目
git clone https://github.com/RengarJS/rengar-admin-python.git
cd rengar-admin-python

# 安装项目依赖
pdm install
```

### 2. 环境配置

项目支持三种环境：开发(dev)、测试(test)、生产(prod)。每种环境使用对应的配置文件：

```bash
# 复制开发环境配置文件
cp .env.example .env.dev

# 根据实际情况修改配置
vim .env.dev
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

在本地运行时，请先启动已有的 MySQL 和 Redis，并在 `.env.dev` 中配置连接地址。Compose 不再创建数据库服务。

### 4. 数据库迁移

项目使用 Alembic 进行数据库迁移管理，首次运行需要创建表结构：

```bash
# 运行数据库迁移，创建表结构
pdm run alembic upgrade head
```

### 5. 初始化数据

首次运行项目前，需要初始化一些基础数据：

```bash
# 创建默认管理员账户（用户名: admin, 密码: admin2025）
pdm run sync_user

# 同步路由权限到数据库
pdm run sync_permission
```

### 6. 运行项目

项目提供了多种运行环境的命令：

```bash
# 启动开发服务器（开发环境）
pdm run dev

# 启动测试服务器（测试环境）
pdm run test

# 启动生产服务器（生产环境）
pdm run prod
```

默认情况下，开发服务器会在 `http://127.0.0.1:8000` 启动。

### 7. 访问 API 文档

项目提供了自动生成的 API 文档：

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 🚀 Docker Compose 部署

Compose 只运行应用，使用预先构建并推送的镜像；MySQL 和 Redis 使用已有容器。以下网络准备只需在服务器执行一次：

```bash
docker network create shared-services
docker network connect shared-services mysql8
docker network connect shared-services redis
```

若网络或连接已存在，Docker 会提示已存在；确认后可跳过。MySQL 和 Redis 保持现有本机端口绑定，无需开放公网端口。请先在 MySQL 中创建 `rengar_admin` 数据库和有该数据库权限的独立用户，使用独立密码；并确保用户允许从 Docker 网络连接。Redis 示例使用数据库 1，请确认没有其他项目使用；逻辑数据库不是安全隔离。

例如在服务器执行 `docker exec -it mysql8 mysql -uroot -p` 登录 MySQL，然后执行以下 SQL（先替换为强密码，且不要在不可信场所粘贴密码）：

```sql
CREATE DATABASE IF NOT EXISTS rengar_admin CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rengar_admin'@'%' IDENTIFIED BY '替换为强密码';
GRANT ALL PRIVILEGES ON rengar_admin.* TO 'rengar_admin'@'%';
```

如果用户已存在，先核查现有用户及权限，不要直接重复创建或覆盖密码。将上述账号和密码填入 `.env.prod`。

在构建机器登录镜像仓库后，在项目目录构建 x86_64 镜像并推送（将示例地址换成实际仓库）：

```bash
docker buildx build --platform linux/amd64 -t 仓库域名/命名空间/项目名:v1 --push .
```

将 `docker-compose.yml` 和 `.env.example` 放到服务器部署目录，创建 `.env.prod` 并填写数据库、Redis 密码和独立的随机 token 密钥：

```bash
cp .env.example .env.prod
chmod 600 .env.prod
openssl rand -hex 32
# 编辑 .env.prod，把上面生成的值填入 TOKEN_SECRET_KEY
```

在服务器登录镜像仓库，设置实际镜像地址并启动：

```bash
docker login 仓库域名
export APP_IMAGE=仓库域名/命名空间/项目名:v1
docker compose pull
docker compose up -d
docker compose ps
docker compose logs -f app
```

每次执行 Compose 命令都需设置 `APP_IMAGE`，也可以在部署目录的 `.env` 中配置。`.env.prod` 不进入镜像或版本控制。首次部署需在数据库准备好后执行迁移和初始化：

```bash
docker compose exec app alembic upgrade head
docker compose exec app python -m app.init.sync_user
docker compose exec app python -m app.init.sync_permission
```

默认管理员密码见下文，首次登录后请立即修改。数据库升级和已有生产数据迁移前应先备份。

## 🧪 常用命令

```bash
# 启动开发服务器
pdm run dev

# 启动测试服务器
pdm run test

# 启动生产服务器
pdm run prod

# 创建默认管理员账户
pdm run sync_user

# 同步路由权限到数据库
pdm run sync_permission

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
├── .env.dev                # 开发环境配置
├── .env.test               # 测试环境配置
├── .env.prod               # 生产环境配置
├── docker-compose.yml      # Docker Compose 配置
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