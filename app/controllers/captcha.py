from fastapi import APIRouter, Depends
from app.services.captcha import CaptchaService
from app.schemas.captcha import CaptchaVerifyRequest, CaptchaGenerateResponse
from app.utils.response import ApiResponse

router = APIRouter(
    prefix="/captcha",
    tags=["验证码"],
)


@router.post(
    "/generate",
    summary="生成验证码",
    response_model=ApiResponse[CaptchaGenerateResponse],
)
async def generate_captcha(captcha_service: CaptchaService = Depends()):
    """
    生成图形验证码
    """
    return captcha_service.generate_captcha_response()


# 注意：验证接口主要用于测试，实际业务中验证码验证应在具体业务中进行
@router.post("/verify", summary="验证验证码", response_model=ApiResponse[bool])
async def verify_captcha(
    data: CaptchaVerifyRequest, captcha_service: CaptchaService = Depends()
):
    """
    验证用户输入的验证码（仅用于测试）
    """
    return captcha_service.verify_captcha(data.captcha_id, data.captcha_code)
