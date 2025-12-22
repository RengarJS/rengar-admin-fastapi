from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context

# 导入项目配置和模型
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.core.db import engine
from app.models.base import BaseModel

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 添加模型的MetaData对象以支持自动迁移
target_metadata = BaseModel.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        # 添加自定义类型渲染函数
        render_item=render_item,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    # 使用项目中已配置的引擎
    connectable = engine

    with connectable.connect() as connection:
        context.configure(
            connection=connection, 
            target_metadata=target_metadata,
            # 添加自定义类型比较函数，解决SQLModel类型问题
            compare_type=compare_type,
            # 添加自定义类型渲染函数
            render_item=render_item,
        )

        with context.begin_transaction():
            context.run_migrations()


def compare_type(context, inspected_column, metadata_column, inspected_type, metadata_type):
    """
    比较类型时的自定义函数，解决SQLModel类型问题
    """
    # 忽略类型比较，避免生成错误的类型引用
    return False


def render_item(type_, item, autogen_context):
    """
    自定义类型渲染函数，将SQLModel类型转换为SQLAlchemy标准类型
    """
    # 处理SQLModel的AutoString类型
    if type_ == "column" and hasattr(item, 'type'):
        import sqlmodel
        if isinstance(item.type, sqlmodel.sql.sqltypes.AutoString):
            # 导入所需的类型
            autogen_context.imports.add("from sqlalchemy import String")
            # 返回使用标准SQLAlchemy类型的字符串表示
            return "sa.Column(%(name)r, String(%(length)s), %(nullable)s)" % {
                "name": item.name,
                "length": getattr(item.type, 'length', 255),
                "nullable": "nullable=False" if not getattr(item, 'nullable', True) else "nullable=True"
            }
    
    # 对于其他类型，使用默认渲染
    return False


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()