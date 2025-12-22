# models.py
from enum import IntEnum
from typing import Optional
from sqlmodel import Field
from .base import BaseModel
from app.core.const import StatusEnum


class TypeEnum(IntEnum):
    menu = 1  # 菜单
    button = 2  # 按钮


class MenuModel(BaseModel, table=True):
    __tablename__ = "menus"
    name: str = Field(nullable=False, max_length=50)
    sort: int = Field(nullable=False, default=1)
    status: StatusEnum = Field(nullable=False, default=StatusEnum.enabled)
    type: TypeEnum = Field(nullable=False)
    parent_id: int = Field(nullable=False)
    code: str = Field(nullable=False, unique=True, min_length=1, max_length=50)
    permission_id: Optional[int] = Field(nullable=True)
