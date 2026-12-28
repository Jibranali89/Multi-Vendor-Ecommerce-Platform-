"""Password hashing (bcrypt) and JWT creation/verification.

Two kinds of tokens, told apart by the "type" claim:
  access -> proves who is logged in (sent in the Authorization header)
  verify -> sent by email, can ONLY verify an address (cannot be used to log in)
"""
from datetime import datetime, timedelta, timezone
import bcrypt
import jwt
from app.core.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode(), hashed.encode())


def _make_token(user_id: int, token_type: str, lifetime: timedelta, extra=None) -> str:
    payload = {"sub": str(user_id), "type": token_type,
               "exp": datetime.now(timezone.utc) + lifetime}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_access_token(user_id: int, role: str) -> str:
    return _make_token(user_id, "access",
                       timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES), {"role": role})


def create_verify_token(user_id: int) -> str:
    return _make_token(user_id, "verify", timedelta(hours=settings.VERIFY_TOKEN_EXPIRE_HOURS))


def decode_token(token: str, expected_type: str = "access") -> dict:
    """Raises jwt.PyJWTError if the token is invalid, expired or of the wrong type."""
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    if payload.get("type") != expected_type:
        raise jwt.InvalidTokenError("wrong token type")
    return payload
