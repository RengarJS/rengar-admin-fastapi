from pydantic import Field
from .base import BaseModel as BaseSchema


class CaptchaGenerateResponse(BaseSchema):
    """验证码生成响应"""

    captcha_id: str = Field(..., description="验证码ID")
    image: str = Field(..., description="验证码图片(base64编码)")


class CaptchaVerifyRequest(BaseSchema):
    """验证码验证请求"""

    captcha_id: str = Field(..., description="验证码ID")
    captcha_code: str = Field(..., description="用户输入的验证码")
