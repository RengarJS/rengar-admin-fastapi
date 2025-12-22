from passlib.context import CryptContext
from typing import Final

pwd_context: Final[CryptContext] = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    # 验证时无需处理长度，Passlib会自动处理
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    if not password:
        raise ValueError("密码不能为空")

    return pwd_context.hash(password)
