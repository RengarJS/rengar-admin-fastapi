from typing import List, Optional
from pydantic import Field

from app.core.const import StatusEnum
from app.models.menu import TypeEnum
from .base import BaseModel, TimeMixin


class MenuAddRequest(BaseModel):
    name: str = Field(..., max_length=50, description="菜单名称")
    sort: int = Field(default=1, description="排序")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="状态")
    type: TypeEnum = Field(..., description="菜单类型，1 表示菜单，2 表示按钮")
    parent_id: int = Field(..., description="父级菜单ID, 0 表示根菜单")


class MenuEditRequest(MenuAddRequest):
    id: int = Field(..., description="菜单ID")


class MenuButtonListRequest(BaseModel):
    parent_id: int = Field(..., description="父级菜单ID")


class MenuButtonListResponse(BaseModel, TimeMixin):
    id: int
    name: str
    sort: int
    status: StatusEnum
    type: TypeEnum
    parent_id: int
    code: str


class MenuTreeResponse(BaseModel, TimeMixin):
    id: int
    name: str
    sort: int
    status: StatusEnum
    type: TypeEnum
    parent_id: int
    code: str
    children: Optional[List["MenuTreeResponse"]] = None

    class Config:
        from_attributes = True


# 修复循环引用
MenuTreeResponse.model_rebuild()


class MenuDetailResponse(BaseModel, TimeMixin):
    id: int
    name: str
    sort: int
    status: StatusEnum
    type: TypeEnum
    parent_id: int
