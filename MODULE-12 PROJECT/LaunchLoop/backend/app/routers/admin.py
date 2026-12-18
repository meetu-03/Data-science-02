"""Admin management router."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import require_admin
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.word_repository import WordRepository
from app.services.admin_service import AdminService
from app.utils.response import success_response

router = APIRouter(prefix="/admin", tags=["Admin"])


def get_admin_service() -> AdminService:
    return AdminService(UserRepository(), WordRepository())


@router.get("/users")
def list_users(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
):
    data = admin_service.list_users(db=db, page=page, limit=limit)
    return success_response(data=data.model_dump(mode="json"), message="Users retrieved successfully")


@router.get("/words")
def list_words(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
):
    data = admin_service.list_words(db=db, page=page, limit=limit)
    return success_response(data=data.model_dump(mode="json"), message="Cached words retrieved successfully")


@router.delete("/words/{word_id}")
def delete_word(
    word_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
    admin_service: AdminService = Depends(get_admin_service),
):
    admin_service.delete_word(db=db, word_id=word_id)
    return success_response(data={"deleted_id": word_id}, message="Word deleted successfully")
