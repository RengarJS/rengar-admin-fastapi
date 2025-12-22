from datetime import datetime, timedelta, timezone
from typing import Optional
import jwt
from jwt import PyJWTError
import json

from app.core.config import settings
from app.core.redis import redis_client
from app.models import UserModel

SECRET_KEY = settings.token_secret_key
ALGORITHM = settings.token_algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.token_expire_minutes


class TokenPayload:
    """Token 载荷数据结构"""

    def __init__(self, id: int, username: str):
        self.id = id
        self.username = username


def create_token(user: UserModel):
    """生成访问令牌，将用户ID和用户名存储在令牌中，并将其存储在Redis中作为有效token"""
    # 将用户信息放入令牌数据中
    data = {
        "sub": user.username,  # 标准字段，存储用户名
        "id": user.id,  # 自定义字段，存储用户ID
    }

    # 设置过期时间
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    data.update({"exp": expire})
    encoded_jwt = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

    # 将token存储到Redis中作为有效token
    expire_seconds = int((expire - datetime.now(timezone.utc)).total_seconds())
    redis_client.set(f"valid_token:{user.id}:{encoded_jwt}", "1", expire=expire_seconds)

    return encoded_jwt


def verify_token(token: str) -> Optional[TokenPayload]:
    """验证令牌并返回用户信息，只有在Redis中存在的token才被认为是有效的"""
    # 尝试从Redis缓存获取验证结果
    cached_verification = redis_client.get(f"token_verification:{token}")
    if cached_verification:
        try:
            data = json.loads(cached_verification)
            # 如果缓存的结果是None，说明token无效
            if data is None:
                return None
            return TokenPayload(id=data["id"], username=data["username"])
        except (json.JSONDecodeError, KeyError):
            # 如果缓存解析失败，继续执行正常流程
            pass

    try:
        # 解码token获取payload
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: int = payload.get("id")
        username: str = payload.get("sub")

        if id is None or username is None:
            # 缓存验证结果
            try:
                redis_client.set(
                    f"token_verification:{token}", json.dumps(None), expire=300
                )  # 缓存5分钟
            except Exception:
                pass
            return None

        # 检查token是否在有效token列表中（这是关键的验证步骤）
        if not redis_client.exists(f"valid_token:{id}:{token}"):
            # 缓存验证结果
            try:
                redis_client.set(
                    f"token_verification:{token}", json.dumps(None), expire=300
                )  # 缓存5分钟
            except Exception:
                pass
            return None

        token_payload = TokenPayload(id=id, username=username)

        # 缓存验证结果
        try:
            data = {"id": id, "username": username}
            redis_client.set(
                f"token_verification:{token}", json.dumps(data), expire=300
            )  # 缓存5分钟
        except Exception:
            pass

        return token_payload
    except PyJWTError:
        # 缓存验证结果
        try:
            redis_client.set(
                f"token_verification:{token}", json.dumps(None), expire=300
            )  # 缓存5分钟
        except Exception:
            pass
        return None


def invalidate_tokens(id: int) -> bool:
    """使用户的所有token失效"""
    try:
        # 查找用户的所有有效token并删除
        pattern = f"valid_token:{id}:*"
        token_keys = redis_client.keys(pattern)
        if token_keys:
            # 删除所有匹配的键
            redis_client.client.delete(*token_keys)

            # 清除所有相关的token验证缓存和用户信息缓存
            for key in token_keys:
                token = key.split(":", 2)[2]  # 提取token部分
                redis_client.delete(f"token_verification:{token}")
                redis_client.delete(f"user_info:{token}")

        return True
    except Exception:
        return False
