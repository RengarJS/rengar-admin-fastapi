from sqlmodel import SQLModel, Field
from datetime import datetime, timezone
from typing import Optional


class BaseModel(SQLModel):
    """基础模型，包含通用字段"""

    # ID字段设置为主键，数据库自增
    id: Optional[int] = Field(
        default=None, primary_key=True, sa_column_kwargs={"autoincrement": True}
    )

    # 创建时间，默认为当前UTC时间
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={"nullable": False},
    )

    # 更新时间，默认为当前UTC时间，更新时自动更新
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        sa_column_kwargs={
            "nullable": False,
            "onupdate": lambda: datetime.now(timezone.utc),
        },
    )
