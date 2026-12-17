import os
from pathlib import Path
from urllib.parse import quote_plus
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


# === 通过 env 环境变量指定当前环境 ===
ENV = os.getenv("env")  # 注意：这里用小写 'env'
if ENV not in ("dev", "test", "prod"):
    raise ValueError("Environment variable 'env' must be one of: dev, test, prod")

print(f"🚀 Current environment: {ENV}")

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 构建配置文件列表：仅加载特定环境配置文件
env_files = []
specific_env_file = BASE_DIR / "env" / f".env.{ENV}"

if specific_env_file.exists():
    env_files.append(specific_env_file)
    print(f"📄 Loading specific environment config: {specific_env_file}")
else:
    print(f"📄 No environment config file at {specific_env_file}; using environment variables")

print(f"📁 Config files to load: {env_files}")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=env_files,
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # 服务器配置
    api_host: str = Field(default="127.0.0.1")
    api_port: int = Field(default=8000, ge=1, le=65535)
    debug: bool = Field(default=False)

    # 数据库配置（拆分形式）
    db_host: str = Field(..., description="数据库主机地址")
    db_port: int = Field(..., description="数据库端口")
    db_username: str = Field(..., description="数据库用户名")
    db_password: str = Field(..., description="数据库密码")
    db_database: str = Field(..., description="数据库名")
    db_pool_size: int = Field(default=5, ge=1, le=100)
    db_echo: bool = Field(
        default=False, description="是否打印SQL语句（调试时设为True）"
    )

    @property
    def db_url(self) -> str:
        """动态生成数据库连接URL"""
        return f"mysql+pymysql://{quote_plus(self.db_username)}:{quote_plus(self.db_password)}@{self.db_host}:{self.db_port}/{self.db_database}"

    # 安全配置
    token_secret_key: str = Field(..., description="token秘钥")
    token_algorithm: str = Field(..., description="token算法")
    token_expire_minutes: int = Field(..., description="token过期时间（分钟）")

    # Redis配置
    redis_host: str = Field(..., description="Redis主机地址")
    redis_port: int = Field(..., description="Redis端口")
    redis_db: int = Field(..., description="Redis数据库编号")
    redis_password: str = Field(..., description="Redis密码")


# 创建全局配置实例
settings = Settings()
print(f"✅ Configuration loaded successfully for environment: {ENV}")
