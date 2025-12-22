# models.py
from sqlmodel import Field

from app.core.const import StatusEnum
from .base import BaseModel


class RoleModel(BaseModel, table=True):
    __tablename__ = "roles"
    name: str = Field(unique=True, min_length=4, max_length=20, description="角色名称")
    status: StatusEnum = Field(
        nullable=False, default=StatusEnum.enabled, description="角色状态"
    )
    sort: int = Field(nullable=False, default=1, description="排序")
    is_admin: bool = Field(nullable=False, default=False, description="是否为管理员角色")
