# 项目维护指南

## 项目概况

- 本项目是 Rengar Admin 的 Python 参考实现后端服务，基于 **Python 3.13**、**FastAPI**、**SQLModel / SQLAlchemy**、**Alembic**、**MySQL 8** 和 **Redis 7** 构建，提供 RBAC 权限管理、Token 会话认证和滑块拼图验证码等基础能力。`rengar-admin-springboot` 与 `rengar-admin-nestjs` 均以本项目的接口契约、表结构与缓存约定为基准实现，调整对外契约时需留意跨后端一致性。
- 使用 **uv** 管理依赖与虚拟环境（`pyproject.toml`、`uv.lock`，默认配置清华 PyPI 源）；增删依赖时同步维护 `uv.lock`。
- 目录结构：
  - `app/main.py`：FastAPI 应用入口（lifespan 检查 Redis、注册异常处理器、中间件与根路由）。
  - `app/controllers/`：路由层，汇总于 `app/controllers/__init__.py`。
  - `app/services/`：业务逻辑层，依赖注入工厂位于 `app/services/__init__.py`。
  - `app/models/`：SQLModel 数据库表模型，公共基类为 `app/models/base.py`（自增 `id` 与 UTC `created_at` / `updated_at`）。
  - `app/schemas/`：Pydantic 请求与响应模型，公共基类为 `app/schemas/base.py`。
  - `app/core/`：环境配置（`config.py`）、常量枚举（`const.py`）、数据库会话（`db.py`）与 Redis 客户端封装（`redis.py`）。
  - `app/deps/`：认证与接口鉴权依赖（`auth.py`）。
  - `app/middleware/`：CORS 等中间件（`cors.py`）。
  - `app/utils/`：统一响应（`response.py`）、全局异常（`exception.py`）、随机令牌（`token.py`）、密码哈希（`password.py`）、分页（`page.py`）及滑块验证码图片生成（`captcha_image.py`）。
  - `app/init/`：数据初始化与接口同步脚本（`sync_data.py`、`sync_api.py`、`sync_user.py`）。
  - `alembic/` 与 `sql/rengar_admin.sql`：Alembic 迁移脚本与全量初始化 SQL。
  - `tool/`、`deploy.sh`、`Dockerfile`：命令入口、版本发布与容器部署脚本；`env/` 存放环境模板与本地配置；`mysql/`、`redis/` 存放服务配置。

## 开发约定

- 按 `controllers -> services -> models / schemas` 分层组织代码；Service 通过 `app/services/__init__.py` 暴露 `get_*_service` 依赖工厂注入 `SessionDep`。
- **环境变量加载**：`app/core/config.py` 强制读取小写环境变量 `env`（仅允许 `dev` / `test` / `prod`），据此仅加载对应的 `env/.env.<env>`（文件不存在时回退读取进程环境变量）。运行 `alembic`、`sync_data`、`sync_api`、`sync_user` 或自定义脚本时需显式传入 `env=dev`（或对应环境）；`uv run dev` / `test` / `prod` 已在 `tool/commands.py` 中自动设置。
- **统一响应与异常**：接口统一返回 `ResponseUtil.success(...)` / `fail(...)` / `unauth(...)`（结构 `{ code, message, data }`，成功码 `"000000"`，失败码 `"-1"`，未认证 `"401"`）。业务错误抛出 `HTTPException`，由 `app/utils/exception.py` 统一包装：401 固定输出 `ResponseUtil.unauth()`，参数校验失败（`RequestValidationError`）返回 HTTP 400。
- **Schema 与分页**：请求和响应模型继承 `app/schemas/base.py` 的 `BaseModel`（配置了 `alias_generator=to_camel`、`populate_by_name=True`、`from_attributes=True`），同时兼容 camelCase 与 snake_case 入参并输出 camelCase JSON。分页优先复用 `BasePageRequest`、`BasePageResponse` 以及 `app/utils/page.py` 中的 `auto_build_conditions` / `paginate`。
- **数据模型与业务不变量**：
  - 密码统一使用 `app/utils/password.py`（Passlib + Bcrypt `$2b$`）；`pyproject.toml` 锁定了 `bcrypt==4.0.1` 以兼容 `passlib==1.7.4`，不要随意升级 `bcrypt`。
  - 数据库 `status` / `type` 字段为 MySQL `ENUM('disabled','enabled')` / `ENUM('menu','button')`，API 层使用 `StatusEnum`（`0` / `1`）与 `TypeEnum`（`1` / `2`）。
  - 菜单与按钮共用 `menus` 表，`code` 由 `MenuService` 自动生成（`menu0001` / `btn0001`），编辑时不可修改，存在子项时禁止删除。
  - 管理员角色（`is_admin=True`）禁止修改、删除或重配菜单/接口。

## 认证、RBAC 与 Redis 约定

- **滑块验证码与登录**：登录前须校验滑块并消费一次性 `captcha_token`；验证码键为 `captcha:{id}` 和 `captcha:token:{token}`（TTL 120 秒），依赖 Redis 6.2+ 的 `GETDEL`（`RedisClient.get_del`）原子读取并删除，防止并发重放。
- **Token 与会话撤销**：使用 32 字节随机令牌，在 Redis 写入带过期时间的 `valid_token:{sha256}`，值为用户 id 和 username 的 JSON，并将摘要登记到 `user_tokens:{user_id}`。登出、改密、禁用或删除用户时必须调用 `invalidate_tokens(user_id)` 精准撤销会话，不要用 `KEYS` / `SCAN` 扫描键空间。
- **菜单与接口解耦的 RBAC**：
  - `roles_menus` 仅控制前端菜单和按钮显隐；后端接口权限由 `roles_apis` 按 `(role_id, api_method, api_path)` 独立绑定。
  - 仅需登录校验的接口（如 `/auth/detail`、`/auth/logout`、`/auth/password`）使用 `Depends(get_current_user)`；需受 RBAC 管控的业务接口必须挂载 `Depends(check_api)`。
  - `check_api` 采用**默认拒绝**策略：超级管理员直接放行；普通用户访问挂有 `check_api` 但尚未同步到 `apis` 表、已禁用、或未绑定到其已启用角色的接口一律返回 403。
  - 新增或调整挂有 `check_api` 的路由路径、方法、`tags` 或 `summary` 后，应运行 `env=dev uv run sync_api` 增量同步 `apis` 表，并视需要同步更新 `sql/rengar_admin.sql`。

## 数据库迁移与初始化

- 变更表结构时，先确保模型已在 `app/models/__init__.py` 导出并被加载（`alembic/env.py` 依赖 `BaseModel.metadata`），再执行 `env=dev uv run alembic revision --autogenerate -m "..."` 生成迁移并人工核对（`alembic/env.py` 关闭了 `compare_type` 并自定义了 SQLModel `AutoString` 渲染）。
- `sql/rengar_admin.sql` 及 `env=dev uv run sync_data` 会先 `DROP TABLE IF EXISTS` 再重建表并导入基础数据，**具有破坏性**，仅用于空库或明确确认可覆盖数据的环境。
- `env=dev uv run sync_api` 按 `(method, path)` 幂等增量同步受 `check_api` 保护的路由，保留既有 `id` 与手动启停 `status`，不会自动删除代码已移除的旧接口（仅打印提示）。
- `env=dev uv run sync_user` 幂等创建默认超级管理员角色与账号（`admin` / `admin@2027`）。

## 受保护的文件

除非用户明确要求修改对应内容或执行相关发布操作，否则不要修改、删除或覆盖以下文件：

- `env/.env.dev`、`env/.env.test`、`env/.env.prod` 及其他被忽略的本地环境文件或凭据文件；不要输出、提交或复制其中的敏感值（包括数据库密码、Redis 密码和部署 SSH 凭据）。
- `Dockerfile`、`.dockerignore`、`deploy.sh`、`tool/publish.py`、`mysql/conf.d/my.cnf`、`redis/redis.conf`。
- `alembic/versions/` 下已生成的历史迁移文件；不要修改已应用的历史迁移，应新增迁移文件。
- `pyproject.toml` 中的 `version` 字段（由发布流程维护）及 `AGENTS.md`。

依赖变更需同步维护 `pyproject.toml` 与 `uv.lock`，不要借机升级无关依赖。不要提交 `.venv/`、`__pycache__/`、`*.egg-info/` 或本地环境文件；始终保留用户已有的未提交修改，不覆盖或回退。

## 常用命令和验证

- `uv sync --locked`：按锁文件安装依赖。
- `uv run dev`：以 `env=dev` 启动开发服务器（默认 `http://127.0.0.1:8000`，Swagger `/docs`、ReDoc `/redoc`）。
- `uv run test` / `uv run prod`：以 `test` / `prod` 环境启动应用（注意：`uv run test` 是以测试环境启动服务，**不是**运行单元测试）。
- `env=dev uv run alembic upgrade head`：应用数据库迁移。
- `env=dev uv run sync_api`：增量同步受控接口到 `apis` 表。
- `env=dev uv run sync_data`：执行 `sql/rengar_admin.sql` 重建表并初始化数据（破坏性，仅限空库或确认覆盖时使用）。
- `env=dev uv run sync_user`：幂等创建默认管理员角色与账号。
- 当前仓库未内置自动化测试与 Lint 配置；代码改动后应按范围执行语法/导入检查（如 `uv run python -m compileall app tool`）、服务启动检查或对应接口验证，并在结果中说明未执行的检查及原因。

## 部署与发布

- `uv run publish`（入口 `tool/publish.py`）是交互式生产发布命令：校验工作区干净与标签唯一 -> 交互选择新版本并更新 `pyproject.toml` / `uv.lock` -> 调用 `deploy.sh` 在本机构建 `linux/amd64` Docker 镜像并通过 SSH 传输替换服务器上的 `rengar-admin-python` 容器（接入 `shared-services` 网络中的 `mysql8` 与 `redis`）-> 执行 `/docs` 健康检查及 MySQL / Redis 连通性检查 -> 提交版本变更并创建、推送 `vX.Y.Z` 附注标签（仅推标签，不自动推分支）。
- 该命令会变更生产容器、项目版本号与远程标签，**仅在用户明确要求发布时执行**，不要当作普通验证命令。
- 部署脚本不会覆盖服务器上的 `/opt/rengar-admin-python/env/.env.prod`，也不会自动迁移数据库或初始化账号。
