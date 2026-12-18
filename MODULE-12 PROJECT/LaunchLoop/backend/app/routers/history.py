"""Authenticated user search history router."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.repositories.history_repository import HistoryRepository
from app.services.history_service import HistoryService
from app.utils.response import success_response

router = APIRouter(prefix="/history", tags=["Search History"])


def get_history_service() -> HistoryService:
    return HistoryService(HistoryRepository())


@router.get("")
def list_history(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    history_service: HistoryService = Depends(get_history_service),
):
    data = history_service.list_user_history(db=db, user_id=current_user.id, page=page, limit=limit)
    return success_response(data=data.model_dump(mode="json"), message="Search history retrieved successfully")


@router.delete("/{history_id}")
def delete_history_item(
    history_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    history_service: HistoryService = Depends(get_history_service),
):
    history_service.delete_history_item(db=db, history_id=history_id, user_id=current_user.id)
    return success_response(data={"deleted_id": history_id}, message="History item removed successfully")


@router.delete("")
def clear_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    history_service: HistoryService = Depends(get_history_service),
):
    removed_count = history_service.clear_history(db=db, user_id=current_user.id)
    return success_response(data={"cleared": removed_count}, message="Search history cleared successfully")
