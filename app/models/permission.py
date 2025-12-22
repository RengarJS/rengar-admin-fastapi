# models.py
from sqlmodel import Field

from app.core.const import StatusEnum
from .base import BaseModel


class PermissionModel(BaseModel, table=True):
    __tablename__ = "permissions"
    name: str = Field(nullable=False, max_length=50)
    path: str = Field(nullable=False, unique=True, min_length=3, max_length=200)
    status: StatusEnum = Field(nullable=False, default=StatusEnum.enabled)
