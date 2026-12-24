from fastapi import APIRouter, Depends

from app.schemas.captcha import (
    CaptchaGenerateResponse,
    CaptchaVerifyRequest,
    CaptchaVerifyResponse,
)
from app.services.captcha import CaptchaService
from app.utils.response import ApiResponse

router = APIRouter(
    prefix="/captcha",
    tags=["验证码"],
)


@router.post(
    "/generate",
    summary="生成滑块拼图验证码",
    response_model=ApiResponse[CaptchaGenerateResponse],
)
async def generate_captcha(captcha_service: CaptchaService = Depends()):
    """
    生成滑块拼图验证码
    """
    return captcha_service.generate_captcha_response()


@router.post(
    "/verify",
    summary="校验滑块拼图验证码",
    response_model=ApiResponse[CaptchaVerifyResponse],
)
async def verify_captcha(
    data: CaptchaVerifyRequest, captcha_service: CaptchaService = Depends()
):
    """
    校验滑块拼图坐标并签发一次性登录凭证
    """
    return captcha_service.verify_captcha(data)
