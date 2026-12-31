from pydantic import Field

from .base import BaseModel


class AuthPublicKeyResponse(BaseModel):
    public_key: str = Field(..., description="RSA 公钥（PEM 格式）")


class AuthLoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=20, description="用户名")
    password: str = Field(..., min_length=1, max_length=2048, description="RSA 加密后的密码")
    captcha_token: str = Field(..., min_length=1, description="滑块校验一次性凭证")


class AuthLoginResponse(BaseModel):
    token: str = Field(..., description="访问令牌")


class AuthDetailResponse(BaseModel):
    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    codes: list[str] = Field(..., description="用户角色代码")


class AuthPasswordRequest(BaseModel):
    old_password: str = Field(..., min_length=1, max_length=2048, description="RSA 加密后的旧密码")
    new_password: str = Field(..., min_length=1, max_length=2048, description="RSA 加密后的新密码")
