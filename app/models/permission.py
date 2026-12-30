from sqlalchemy import UniqueConstraint
from sqlmodel import Field

from app.core.const import StatusEnum
from .base import BaseModel


class PermissionModel(BaseModel, table=True):
    __tablename__ = "permissions"
    __table_args__ = (
        UniqueConstraint("method", "path", name="uq_permissions_method_path"),
    )

    name: str = Field(nullable=False, max_length=50)
    group: str = Field(nullable=False, default="默认分组", max_length=50)
    method: str = Field(nullable=False, default="POST", max_length=16)
    path: str = Field(nullable=False, min_length=1, max_length=200)
    status: StatusEnum = Field(nullable=False, default=StatusEnum.enabled)
