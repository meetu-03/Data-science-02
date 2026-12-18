"""Authentication router."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, UserProfile
from app.services.auth_service import AuthService
from app.utils.response import success_response

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_auth_service() -> AuthService:
    return AuthService(UserRepository())


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
):
    data = auth_service.register(db, payload)
    return success_response(data=data.model_dump(mode="json"), message="Account registered successfully")


@router.post("/login")
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
    auth_service: AuthService = Depends(get_auth_service),
):
    data = auth_service.login(db, payload)
    return success_response(data=data.model_dump(mode="json"), message="Logged in successfully")


@router.post("/logout")
def logout():
    return success_response(data={"logged_out": True}, message="Logged out successfully")


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    profile = UserProfile.model_validate(current_user)
    return success_response(data=profile.model_dump(mode="json"), message="Profile retrieved successfully")
