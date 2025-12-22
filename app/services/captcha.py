import base64
import random
import string
from captcha.image import ImageCaptcha
from app.core.redis import redis_client
from fastapi import HTTPException, status
from app.schemas.captcha import CaptchaGenerateResponse, CaptchaVerifyRequest
from app.utils.response import ResponseUtil, ApiResponse


class CaptchaService:
    def __init__(self):
        # 初始化验证码生成器
        self.image_captcha = ImageCaptcha(width=160, height=60)

    def generate_captcha(self) -> tuple[str, str]:
        """
        生成图形验证码

        Returns:
            tuple: (captcha_id, image_base64) 验证码ID和图片的base64编码
        """
        # 生成随机验证码文本（4位字母数字组合）
        captcha_text = "".join(
            random.choices(string.ascii_uppercase + string.digits, k=4)
        )

        # 生成唯一验证码ID
        captcha_id = "".join(random.choices(string.ascii_letters + string.digits, k=32))

        # 生成验证码图片
        image_data = self.image_captcha.generate(captcha_text)

        # 将图片转换为base64编码并添加前缀
        image_bytes = image_data.read()
        image_base64 = base64.b64encode(image_bytes).decode("utf-8")
        # 添加适当的前缀，以便前端可以直接使用
        image_with_prefix = f"data:image/png;base64,{image_base64}"

        # 将验证码文本存储到Redis中，设置5分钟过期时间
        redis_client.set(f"captcha:{captcha_id}", captcha_text.lower(), expire=300)

        return captcha_id, image_with_prefix

    def generate_captcha_response(self) -> ApiResponse[CaptchaGenerateResponse]:
        """
        生成验证码响应对象

        Returns:
            CaptchaGenerateResponse: 验证码响应对象
        """
        captcha_id, image_base64 = self.generate_captcha()
        response = CaptchaGenerateResponse(captcha_id=captcha_id, image=image_base64)
        return ResponseUtil.success(response)

    def verify_captcha(self, captcha_id: str, user_input: str) -> ApiResponse[bool]:
        """
        验证用户输入的验证码

        Args:
            captcha_id: 验证码ID
            user_input: 用户输入的验证码

        Returns:
            bool: 验证是否成功

        Raises:
            HTTPException: 验证码无效或已过期
        """
        # 从Redis中获取验证码文本
        stored_captcha = redis_client.get(f"captcha:{captcha_id}")

        if not stored_captcha:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="验证码已过期或不存在"
            )

        # 验证用户输入（不区分大小写）
        if stored_captcha != user_input.lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="验证码错误"
            )

        # 验证成功后删除验证码（一次性使用）
        redis_client.delete(f"captcha:{captcha_id}")

        return ResponseUtil.success(True)
