from pydantic import BaseModel as Model, ConfigDict, Field
from pydantic.alias_generators import to_camel
from datetime import datetime
from typing import Generic, List, TypeVar


class BaseModel(Model):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,  # 允许 ORM 模型转换
        extra="ignore",  # 可选：忽略额外字段
    )


class TimeMixin:
    """时间字段Mixin，用于在需要时间字段的模型中复用"""

    created_at: datetime
    updated_at: datetime


class BasePrimaryKeyRequest(BaseModel):
    id: int = Field(nullable=False)


class BasePageRequest(BaseModel):
    current: int = Field(min=1, description="页码")
    size: int = Field(min=1, description="每页数量")


T = TypeVar("T")


class BasePageResponse(BaseModel, Generic[T]):
    current: int
    size: int
    total: int
    pages: int
    records: List[T]
