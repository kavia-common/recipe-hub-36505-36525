import os
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

# Password hashing context (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# PUBLIC_INTERFACE
def get_password_hash(password: str) -> str:
    """
    Hash a plaintext password using bcrypt.

    Args:
        password: Plaintext password.

    Returns:
        Bcrypt hash of the password.
    """
    return pwd_context.hash(password)


# PUBLIC_INTERFACE
def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plaintext password against its hash.

    Args:
        plain_password: Provided plaintext password.
        hashed_password: Stored hash to verify against.

    Returns:
        True if the password matches, False otherwise.
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False


def _get_secret_key() -> str:
    """Internal: retrieve SECRET_KEY from env, fallback for development."""
    return os.getenv("SECRET_KEY", "dev-secret-key-change-me")


def _get_algorithm() -> str:
    """Internal: retrieve ALGORITHM from env, default to HS256."""
    return os.getenv("ALGORITHM", "HS256")


def _get_access_token_expire_minutes() -> int:
    """Internal: retrieve ACCESS_TOKEN_EXPIRE_MINUTES from env."""
    try:
        return int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    except ValueError:
        return 60


# PUBLIC_INTERFACE
def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a signed JWT access token.

    Args:
        subject: Unique subject for the token (e.g., user id or email).
        expires_delta: Optional explicit expiry delta.

    Returns:
        Encoded JWT string.
    """
    to_encode = {"sub": subject}
    now = datetime.now(tz=timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=_get_access_token_expire_minutes()))
    to_encode.update({"exp": expire, "iat": now})
    encoded_jwt = jwt.encode(to_encode, _get_secret_key(), algorithm=_get_algorithm())
    return encoded_jwt


# PUBLIC_INTERFACE
def decode_token(token: str) -> Optional[dict]:
    """
    Decode and validate a JWT token.

    Args:
        token: JWT token string.

    Returns:
        Decoded payload dict if valid, otherwise None.
    """
    try:
        payload = jwt.decode(token, _get_secret_key(), algorithms=[_get_algorithm()])
        return payload
    except JWTError:
        return None
