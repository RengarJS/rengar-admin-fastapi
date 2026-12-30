from typing import Optional
from pydantic import Field, field_validator

from app.core.const import StatusEnum
from .base import BaseModel, BasePageRequest, TimeMixin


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


class RolePermissionItem(BaseModel):
    method: str = Field(..., min_length=3, max_length=16, description="请求方法")
    path: str = Field(..., min_length=1, max_length=200, description="接口路径")

    @field_validator("method")
    @classmethod
    def normalize_method(cls, v: str) -> str:
        normalized = v.strip().upper()
        if not normalized:
            raise ValueError("请求方法不能为空")
        return normalized


class RoleConfigPermissionRequest(BaseModel):
    id: int = Field(..., description="角色ID")
    permissions: list[RolePermissionItem] = Field(..., description="接口权限列表")


class RoleDetailResponse(RoleModel, TimeMixin):
    id: int = Field(..., description="角色ID")
