from datetime import datetime, timedelta, timezone
import jwt
from pwdlib import PasswordHash
from app.core.config import get_settings

hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return hasher.verify(password, password_hash)


def create_token(user_id: int) -> str:
    if len(get_settings().jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET must be at least 32 characters")
    expiry = datetime.now(timezone.utc) + timedelta(days=7)
    return jwt.encode({"sub": str(user_id), "exp": expiry}, get_settings().jwt_secret, algorithm="HS256")


def decode_token(token: str) -> int:
    if len(get_settings().jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET must be at least 32 characters")
    return int(jwt.decode(token, get_settings().jwt_secret, algorithms=["HS256"])["sub"])

