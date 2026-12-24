import json
import secrets
import string

from fastapi import HTTPException, status

from app.core.redis import redis_client
from app.schemas.captcha import (
    CaptchaGenerateResponse,
    CaptchaVerifyRequest,
    CaptchaVerifyResponse,
)
from app.utils.captcha_image import generate_slider_captcha_images
from app.utils.response import ApiResponse, ResponseUtil

ID_ALPHABET = string.ascii_letters + string.digits
CAPTCHA_KEY_PREFIX = "captcha:"
CAPTCHA_TOKEN_KEY_PREFIX = "captcha:token:"
CAPTCHA_TTL_SECONDS = 120
CAPTCHA_TOKEN_TTL_SECONDS = 120
CAPTCHA_TOLERANCE_PX = 5.0
MIN_DRAG_DURATION_MS = 150.0
MAX_DRAG_DURATION_MS = 15000.0
MIN_TRAIL_POINTS = 3


def _random_id(length: int = 32) -> str:
    return "".join(secrets.choice(ID_ALPHABET) for _ in range(length))


class CaptchaService:
    def generate_captcha(self) -> CaptchaGenerateResponse:
        captcha_id = _random_id(32)
        slider = generate_slider_captcha_images()

        payload = json.dumps({"x": slider.x, "y": slider.y})
        redis_client.set(
            f"{CAPTCHA_KEY_PREFIX}{captcha_id}", payload, expire=CAPTCHA_TTL_SECONDS
        )

        return CaptchaGenerateResponse(
            captcha_id=captcha_id,
            background_image=slider.background_image,
            puzzle_image=slider.puzzle_image,
            width=slider.width,
            height=slider.height,
            puzzle_size=slider.puzzle_size,
            y=slider.y,
        )

    def generate_captcha_response(self) -> ApiResponse[CaptchaGenerateResponse]:
        response = self.generate_captcha()
        return ResponseUtil.success(response)

    def verify_captcha(
        self, data: CaptchaVerifyRequest
    ) -> ApiResponse[CaptchaVerifyResponse]:
        redis_key = f"{CAPTCHA_KEY_PREFIX}{data.captcha_id}"
        raw = redis_client.get(redis_key)
        if not raw:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码已过期或不存在",
            )

        # 无论成功或失败均立即删除，防止 X 坐标枚举爆破
        redis_client.delete(redis_key)

        try:
            stored = json.loads(raw)
            target_x = float(stored["x"])
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码已过期或不存在",
            )

        if abs(data.x - target_x) > CAPTCHA_TOLERANCE_PX:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="滑块验证失败，请重试",
            )

        if data.duration is not None and (
            data.duration < MIN_DRAG_DURATION_MS
            or data.duration > MAX_DRAG_DURATION_MS
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="滑块验证失败，请重试",
            )

        if data.trail is not None and len(data.trail) < MIN_TRAIL_POINTS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="滑块验证失败，请重试",
            )

        captcha_token = _random_id(32)
        redis_client.set(
            f"{CAPTCHA_TOKEN_KEY_PREFIX}{captcha_token}",
            "1",
            expire=CAPTCHA_TOKEN_TTL_SECONDS,
        )

        return ResponseUtil.success(CaptchaVerifyResponse(captcha_token=captcha_token))

    def consume_captcha_token(self, captcha_token: str) -> bool:
        token_key = f"{CAPTCHA_TOKEN_KEY_PREFIX}{captcha_token}"
        stored = redis_client.get(token_key)
        if not stored:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="验证码已失效，请重新验证",
            )
        redis_client.delete(token_key)
        return True
