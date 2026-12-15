from datetime import datetime, timedelta, timezone
import secrets
import hashlib

import jwt
from pwdlib import PasswordHash

from backend.app.core.config import settings


# Password hashing configuration
password_hash = PasswordHash.recommended()


# Password Hashing
def hash_password(password: str) -> str:
    return password_hash.hash(password)


# Password Verification
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


# JWT Access Token Creation
def create_access_token(
    subject: str,
    expires_delta: timedelta | None = None,
    token_version: int = 0,
) -> str:

    if not settings.JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY is not configured.")

    if expires_delta is None:
        expires_delta = timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    now = datetime.now(timezone.utc)

    payload = {
        "sub": subject,
        "iat": now,
        "exp": now + expires_delta,
        "type": "access",
        "ver": token_version,
    }

    return jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )


# JWT Access Token Verification
def decode_access_token(token: str) -> dict:

    if not settings.JWT_SECRET_KEY:
        raise RuntimeError("JWT_SECRET_KEY is not configured.")

    payload = jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
    )

    if payload.get("type") != "access":
        raise jwt.InvalidTokenError("Invalid token type.")

    if not payload.get("sub"):
        raise jwt.InvalidTokenError("Token subject is missing.")

    token_version = payload.get("ver")

    if type(token_version) is not int or token_version < 0:
        raise jwt.InvalidTokenError("Invalid token version.")

    return payload


# Refresh Token Generation
def create_refresh_token() -> str:
    """Generate a cryptographically secure opaque refresh token."""

    return secrets.token_urlsafe(48)


# Refresh Token Hashing
def hash_refresh_token(token: str) -> str:
    """Hash refresh token before storing it in the database."""

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


# Refresh Token Expiry
def get_refresh_token_expiry() -> datetime:
    """Calculate refresh token expiration time."""

    return datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )