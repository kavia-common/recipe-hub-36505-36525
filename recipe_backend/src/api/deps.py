from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from src.api.security import decode_token
from src.db.crud import get_user_by_email
from src.db.session import get_db
from src.db.models import User

# OAuth2 password flow using bearer token
# tokenUrl should be relative to API root without leading slash for accurate OpenAPI docs
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


# PUBLIC_INTERFACE
def get_db_dep() -> Depends:  # type: ignore[type-arg]
    """
    Provide a database session dependency.

    Returns:
        FastAPI Depends object that yields a SQLAlchemy Session.
    """
    # The generator get_db yields; FastAPI handles closing.
    return Depends(get_db)


# PUBLIC_INTERFACE
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Resolve and validate the current authenticated user from the Authorization header.

    Args:
        token: Bearer token provided by OAuth2PasswordBearer.
        db: Database session dependency.

    Returns:
        Authenticated User ORM object.

    Raises:
        HTTPException 401 if token invalid or user not found.
    """
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
    subject: Optional[str] = payload.get("sub")
    if subject is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    # We used email as subject for simplicity
    user = get_user_by_email(db, subject)
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user
