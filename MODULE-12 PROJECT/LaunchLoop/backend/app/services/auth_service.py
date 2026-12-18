"""Authentication and JWT token service."""
from datetime import datetime, timedelta, timezone
import jwt
from jwt import InvalidTokenError
from pwdlib import PasswordHash
from sqlalchemy.orm import Session
from app.config import get_settings
from app.middleware.errors import AppError
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AuthTokenData, LoginRequest, RegisterRequest, UserProfile

_password_hasher = PasswordHash.recommended()


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    def hash_password(self, password: str) -> str:
        return _password_hasher.hash(password)

    def verify_password(self, plain_password: str, password_hash: str) -> bool:
        try:
            return _password_hasher.verify(plain_password, password_hash)
        except Exception:
            return False

    def create_access_token(self, user: User) -> str:
        settings = get_settings()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role,
            "type": "access",
            "exp": expires_at,
        }
        return jwt.encode(payload, settings.resolved_jwt_secret, algorithm=settings.jwt_algorithm)

    def register(self, db: Session, payload: RegisterRequest) -> AuthTokenData:
        existing = self.user_repo.get_by_email(db, payload.email)
        if existing:
            raise AppError(
                status_code=409,
                code="EMAIL_ALREADY_EXISTS",
                message="An account with this email address already exists.",
            )
        hashed = self.hash_password(payload.password)
        user = self.user_repo.create(db, name=payload.name, email=payload.email, password_hash=hashed, role="user")
        token = self.create_access_token(user)
        return AuthTokenData(access_token=token, user=UserProfile.model_validate(user))

    def login(self, db: Session, payload: LoginRequest) -> AuthTokenData:
        user = self.user_repo.get_by_email(db, payload.email)
        if not user or not self.verify_password(payload.password, user.password_hash):
            raise AppError(
                status_code=401,
                code="INVALID_CREDENTIALS",
                message="Invalid email or password.",
            )
        token = self.create_access_token(user)
        return AuthTokenData(access_token=token, user=UserProfile.model_validate(user))

    def get_user_from_token(self, db: Session, token: str) -> User:
        settings = get_settings()
        try:
            payload = jwt.decode(token, settings.resolved_jwt_secret, algorithms=[settings.jwt_algorithm])
            user_id = int(payload["sub"])
        except (InvalidTokenError, KeyError, ValueError) as exc:
            raise AppError(status_code=401, code="INVALID_TOKEN", message="Invalid or expired access token.") from exc

        if payload.get("type") != "access":
            raise AppError(status_code=401, code="INVALID_TOKEN", message="Invalid token type.")

        user = self.user_repo.get_by_id(db, user_id)
        if not user:
            raise AppError(status_code=401, code="UNAUTHORIZED", message="User account not found.")
        return user
