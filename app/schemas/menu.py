from pydantic import Field
from typing import Optional, List
from .base import BaseModel, TimeMixin
from app.core.const import StatusEnum
from app.models.menu import TypeEnum


class MenuAddRequest(BaseModel):
    name: str = Field(..., max_length=50, description="菜单名称")
    sort: int = Field(nullable=False, default=1, description="排序")
    status: StatusEnum = Field(
        nullable=False, default=StatusEnum.enabled, description="状态"
    )
    type: TypeEnum = Field(
        ..., nullable=False, description="菜单类型， 1 表示菜单， 2 表示按钮"
    )
    parent_id: int = Field(..., nullable=False, description="父级菜单ID, 0 表示根菜单")
    permission_id: Optional[int] = Field(default=None, description="权限ID")


class MenuEditRequest(MenuAddRequest):
    id: int = Field(..., nullable=False, description="菜单ID")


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
    permission_id: Optional[int] = None


class MenuTreeResponse(BaseModel, TimeMixin):
    id: int
    name: str
    sort: int
    status: StatusEnum
    type: TypeEnum
    parent_id: int
    code: str
    permission_id: Optional[int] = None
    children: Optional[List["MenuTreeResponse"]] = None

    class Config:
        # from_attributes = True 允许模型从具有属性的对象（如ORM模型）创建实例
        # 例如：MenuTreeResponse.model_validate(menu_model) 其中 menu_model 是一个 ORM 对象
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
    permission_id: Optional[int]
