import hashlib
import json
import re
import secrets
from dataclasses import dataclass

from app.core.config import settings
from app.core.redis import redis_client
from app.models import UserModel


@dataclass
class TokenPayload:
    id: int
    username: str


def create_token(user: UserModel) -> str:
    token = secrets.token_hex(32)
    digest = hashlib.sha256(token.encode()).hexdigest()
    ttl = max(1, settings.token_expire_minutes * 60)
    data = json.dumps({"id": user.id, "username": user.username})
    redis_client.set(f"valid_token:{digest}", data, expire=ttl)
    redis_client.sadd(f"user_tokens:{user.id}", digest, expire=ttl)
    return token


def verify_token(token: str) -> TokenPayload | None:
    if not re.fullmatch(r"[0-9a-f]{64}", token):
        return None
    digest = hashlib.sha256(token.encode()).hexdigest()
    raw = redis_client.get(f"valid_token:{digest}")
    if not raw:
        return None
    try:
        data = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    user_id, username = data.get("id"), data.get("username")
    if type(user_id) is not int or user_id <= 0 or not isinstance(username, str) or not username:
        return None
    if not redis_client.sismember(f"user_tokens:{user_id}", digest):
        return None
    return TokenPayload(user_id, username)


def invalidate_tokens(id: int) -> bool:
    key = f"user_tokens:{id}"
    digests = redis_client.smembers(key)
    redis_client.delete(key, *(f"valid_token:{digest}" for digest in digests))
    return True
