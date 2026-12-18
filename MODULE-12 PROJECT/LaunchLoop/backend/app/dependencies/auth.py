"""Authentication and authorization dependencies."""
from fastapi import Depends, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.middleware.errors import AppError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

_auth_service = AuthService(UserRepository())


def _extract_bearer_token(authorization: str | None) -> str | None:
    if not authorization:
        return None
    if not authorization.startswith("Bearer "):
        return None
    token = authorization[7:].strip()
    return token or None


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    token = _extract_bearer_token(authorization)
    if not token:
        raise AppError(status_code=401, code="UNAUTHORIZED", message="Authentication is required.")
    return _auth_service.get_user_from_token(db, token)


def get_optional_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User | None:
    token = _extract_bearer_token(authorization)
    if not token:
        return None
    try:
        return _auth_service.get_user_from_token(db, token)
    except AppError:
        return None


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise AppError(status_code=403, code="FORBIDDEN", message="Administrator access is required.")
    return user
