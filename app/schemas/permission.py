from pydantic import Field
from typing import Optional

from app.core.const import StatusEnum
from .base import (
    BaseModel,
    TimeMixin,
    BasePageRequest,
)


class PermissionModal(BaseModel):
    name: str = Field(..., max_length=50, description="权限名称")
    path: str = Field(..., min_length=3, max_length=200, description="权限路径")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="权限状态")


class PermissionAddRequest(PermissionModal):
    pass


class PermissionEditRequest(PermissionModal):
    id: int = Field(..., description="权限ID")


class PermissionListPageRequest(BasePageRequest):
    name: Optional[str] = Field(default=None, description="权限名称")
    path: Optional[str] = Field(default=None, description="权限路径")
    status: Optional[StatusEnum] = Field(default=None, description="权限状态")


class PermissionListEnabledRequest(BaseModel):
    status: StatusEnum = Field(default=StatusEnum.enabled, description="权限状态")


class PermissionDetailResponse(PermissionModal, TimeMixin):
    id: int = Field(..., description="权限ID")
