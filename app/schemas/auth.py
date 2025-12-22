from pydantic import Field

from .base import BaseModel


class AuthLoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    password: str = Field(..., min_length=6, max_length=24, description="密码")
    captcha_id: str = Field(..., description="验证码ID")
    captcha_code: str = Field(..., description="验证码")


class AuthLoginResponse(BaseModel):
    token: str = Field(..., description="访问令牌")


class AuthDetailResponse(BaseModel):
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    codes: list[str] = Field(..., description="用户角色代码")


class AuthPasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=6, max_length=24, description="旧密码")
    new_password: str = Field(..., min_length=6, max_length=24, description="新密码")
