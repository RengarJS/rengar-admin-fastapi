from pydantic import Field, field_validator
from typing import Optional, List
from .base import (
    BaseModel,
    TimeMixin,
    BasePageRequest,
)
from app.core.const import StatusEnum


class UserModel(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    password: str = Field(..., min_length=6, max_length=128, description="密码必填")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="用户状态")


class UserAddRequest(UserModel):
    role_ids: List[int] = Field(default=[], description="角色ID列表")


class UserEditRequest(BaseModel):
    id: int = Field(..., description="用户ID")

    username: Optional[str] = Field(
        default=None, min_length=3, max_length=20, description="用户名"
    )
    status: Optional[StatusEnum] = Field(default=None, description="用户状态")
    role_ids: List[int] = Field(default=[], description="角色ID列表")


class UserPasswordRequest(BaseModel):
    id: int = Field(..., description="用户ID")
    new_password: str = Field(
        ..., alias="newPassword", min_length=6, max_length=128, description="新密码"
    )
    confirm_password: str = Field(
        ...,
        alias="confirmPassword",
        min_length=6,
        max_length=128,
        description="确认密码",
    )

    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v, info):
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("两次输入的密码不一致")
        return v

    class Config:
        populate_by_name = True


class UserListPageRequest(BasePageRequest):
    username: Optional[str] = Field(default=None, description="用户名")


class UserPageListItem(BaseModel, TimeMixin):
    id: int = Field(..., description="用户ID")
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="用户状态")


class UserDetailResponse(BaseModel, TimeMixin):
    id: int = Field(..., description="用户ID")
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    status: StatusEnum = Field(default=StatusEnum.enabled, description="用户状态")
    role_ids: List[int] = Field(default=[], description="角色ID列表")
