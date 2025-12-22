from pydantic import Field
from typing import Optional
from .base import BaseModel, TimeMixin, BasePageRequest
from app.core.const import StatusEnum


class RoleModel(BaseModel):
    name: str = Field(..., min_length=2, max_length=20, description="角色名称")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="角色状态")
    sort: int = Field(default=1, description="排序")


class RoleAddRequest(RoleModel):
    pass


class RoleEditRequest(RoleModel):
    id: int = Field(..., description="角色ID")


class RoleListPageRequest(BasePageRequest):
    name: Optional[str] = Field(default=None, description="角色名称")


class RoleConfigMenuRequest(BaseModel):
    id: int = Field(..., description="角色ID")
    menu_ids: list[int] = Field(..., description="菜单列表")


class RoleDetailResponse(RoleModel, TimeMixin):
    id: int = Field(..., description="角色ID")
