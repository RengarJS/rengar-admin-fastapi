from datetime import datetime, timedelta, timezone
import secrets
from typing import Optional

import jwt
from jwt import PyJWTError

from app.core.config import settings
from app.core.redis import redis_client
from app.models import UserModel

SECRET_KEY = settings.token_secret_key
ALGORITHM = settings.token_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.token_expire_minutes

VALID_TOKEN_KEY_PREFIX = "valid_token:"
USER_TOKENS_KEY_PREFIX = "user_tokens:"


class TokenPayload:
    """Token 载荷数据结构"""

    def __init__(self, id: int, username: str):
        self.id = id
        self.username = username


def _valid_token_key(user_id: int, jti: str) -> str:
    return f"{VALID_TOKEN_KEY_PREFIX}{user_id}:{jti}"


def _user_tokens_key(user_id: int) -> str:
    return f"{USER_TOKENS_KEY_PREFIX}{user_id}"


def create_token(user: UserModel) -> str:
    """生成访问令牌，使用 jti 标识并在 Redis 中登记有效会话"""
    jti = secrets.token_hex(16)
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    expire_seconds = max(1, int((expire - now).total_seconds()))

    data = {
        "sub": user.username,  # 标准字段，存储用户名
        "id": user.id,  # 自定义字段，存储用户ID
        "jti": jti,  # 令牌唯一标识，用于精准撤销与会话追踪
        "exp": expire,
    }
    encoded_jwt = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

    # 在 Redis 中登记会话并记录到用户会话集合，避免使用完整 JWT 作为 Key 或扫描全库
    redis_client.set(_valid_token_key(user.id, jti), "1", expire=expire_seconds)
    redis_client.sadd(_user_tokens_key(user.id), jti, expire=expire_seconds)

    return encoded_jwt


def verify_token(token: str) -> Optional[TokenPayload]:
    """验证 JWT 签名与过期时间，并核对 Redis 中有效会话状态"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except PyJWTError:
        return None

    user_id = payload.get("id")
    username = payload.get("sub")
    jti = payload.get("jti")

    if not isinstance(user_id, int) or not isinstance(username, str) or not isinstance(jti, str) or not jti:
        return None

    if not redis_client.exists(_valid_token_key(user_id, jti)):
        return None

    return TokenPayload(id=user_id, username=username)


def invalidate_tokens(id: int) -> bool:
    """使用户的所有有效会话立即失效（基于用户会话集合精准删除，避免 KEYS/SCAN）"""
    user_tokens_key = _user_tokens_key(id)
    jtis = redis_client.smembers(user_tokens_key)

    keys_to_delete = [_valid_token_key(id, jti) for jti in jtis]
    keys_to_delete.append(user_tokens_key)
    redis_client.delete(*keys_to_delete)
    return True
