import base64
import json
from functools import lru_cache

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from fastapi import HTTPException, status

from app.core.redis import redis_client

AUTH_RSA_KEYPAIR_REDIS_KEY = "auth:rsa:keypair"
RSA_KEY_SIZE = 2048


def _generate_rsa_keypair() -> tuple[str, str]:
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=RSA_KEY_SIZE,
    )
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")
    return public_pem, private_pem


def _parse_keypair_json(raw: str) -> tuple[str, str]:
    data = json.loads(raw)
    public_key = data.get("publicKey")
    private_key = data.get("privateKey")
    if not isinstance(public_key, str) or not isinstance(private_key, str):
        raise ValueError("Invalid RSA keypair format in Redis")
    return public_key, private_key


@lru_cache(maxsize=4)
def _load_private_key(private_pem: str):
    return serialization.load_pem_private_key(
        private_pem.encode("utf-8"),
        password=None,
    )


def get_rsa_keypair() -> tuple[str, str]:
    raw = redis_client.get(AUTH_RSA_KEYPAIR_REDIS_KEY)
    if raw:
        return _parse_keypair_json(raw)

    public_pem, private_pem = _generate_rsa_keypair()
    payload = json.dumps({"publicKey": public_pem, "privateKey": private_pem})
    if redis_client.set_nx(AUTH_RSA_KEYPAIR_REDIS_KEY, payload):
        return public_pem, private_pem

    # 并发初始化时其他实例已写入，回读共享密钥对
    existing = redis_client.get(AUTH_RSA_KEYPAIR_REDIS_KEY)
    if existing:
        return _parse_keypair_json(existing)
    return public_pem, private_pem


def get_public_key() -> str:
    public_pem, _ = get_rsa_keypair()
    return public_pem


def decrypt_with_private_key(ciphertext_b64: str, private_pem: str) -> str:
    raw_bytes = base64.b64decode(ciphertext_b64.strip(), validate=True)
    private_key = _load_private_key(private_pem)
    plain_bytes = private_key.decrypt(
        raw_bytes,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return plain_bytes.decode("utf-8")


def decrypt_password(
    ciphertext: str,
    *,
    min_length: int = 6,
    max_length: int = 128,
    field_name: str = "密码",
) -> str:
    try:
        _, private_pem = get_rsa_keypair()
        plain_password = decrypt_with_private_key(ciphertext, private_pem)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="密码解密失败，请刷新页面后重试",
        )

    if len(plain_password) < min_length or len(plain_password) > max_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name}长度必须在{min_length}到{max_length}之间",
        )

    return plain_password
