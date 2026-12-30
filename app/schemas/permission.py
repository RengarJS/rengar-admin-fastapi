from typing import Optional
from pydantic import Field, field_validator

from app.core.const import StatusEnum
from .base import BaseModel, BasePageRequest, TimeMixin


def _normalize_http_method(value: str) -> str:
    normalized = value.strip().upper()
    if not normalized:
        raise ValueError("请求方法不能为空")
    return normalized


class PermissionModal(BaseModel):
    name: str = Field(..., max_length=50, description="权限名称")
    group: str = Field(default="默认分组", min_length=1, max_length=50, description="模块分组")
    method: str = Field(default="POST", min_length=3, max_length=16, description="请求方法")
    path: str = Field(..., min_length=1, max_length=200, description="权限路径")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="权限状态")

    @field_validator("method")
    @classmethod
    def normalize_method(cls, v: str) -> str:
        return _normalize_http_method(v)


class PermissionAddRequest(PermissionModal):
    pass


class PermissionEditRequest(PermissionModal):
    id: int = Field(..., description="权限ID")


class PermissionListPageRequest(BasePageRequest):
    name: Optional[str] = Field(default=None, description="权限名称")
    group: Optional[str] = Field(default=None, description="模块分组")
    method: Optional[str] = Field(default=None, description="请求方法")
    path: Optional[str] = Field(default=None, description="权限路径")
    status: Optional[StatusEnum] = Field(default=None, description="权限状态")

    @field_validator("method")
    @classmethod
    def normalize_method(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        cleaned = v.strip().upper()
        return cleaned or None


class PermissionListEnabledRequest(BaseModel):
    status: StatusEnum = Field(default=StatusEnum.enabled, description="权限状态")


class PermissionDetailResponse(PermissionModal, TimeMixin):
    id: int = Field(..., description="权限ID")
