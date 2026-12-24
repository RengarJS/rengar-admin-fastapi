from typing import Optional

from pydantic import Field

from .base import BaseModel as BaseSchema


class CaptchaTrailPoint(BaseSchema):
    """滑块轨迹点"""

    x: float = Field(..., description="X 坐标")
    y: float = Field(..., description="Y 坐标")
    t: float = Field(..., ge=0, description="相对时间戳(ms)")


class CaptchaGenerateResponse(BaseSchema):
    """滑块拼图验证码生成响应"""

    captcha_id: str = Field(..., description="验证码ID")
    background_image: str = Field(..., description="带缺口的背景图(base64 PNG)")
    puzzle_image: str = Field(..., description="拼图块(base64 RGBA PNG)")
    width: int = Field(..., description="背景图宽度")
    height: int = Field(..., description="背景图高度")
    puzzle_size: int = Field(..., description="拼图块尺寸")
    y: int = Field(..., description="拼图块纵坐标")


class CaptchaVerifyRequest(BaseSchema):
    """滑块拼图验证码校验请求"""

    captcha_id: str = Field(..., min_length=1, description="验证码ID")
    x: float = Field(..., description="用户拖动后的X坐标")
    duration: Optional[float] = Field(default=None, ge=0, description="拖动耗时(ms)")
    trail: Optional[list[CaptchaTrailPoint]] = Field(
        default=None, max_length=500, description="拖动轨迹点"
    )


class CaptchaVerifyResponse(BaseSchema):
    """滑块拼图验证码校验响应"""

    captcha_token: str = Field(..., description="一次性登录验证凭证")
