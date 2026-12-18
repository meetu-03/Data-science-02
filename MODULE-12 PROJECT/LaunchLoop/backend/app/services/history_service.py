"""Search history service."""
from sqlalchemy.orm import Session
from app.middleware.errors import AppError
from app.repositories.history_repository import HistoryRepository
from app.schemas.history import HistoryItemSchema, PaginatedHistorySchema


class HistoryService:
    def __init__(self, history_repo: HistoryRepository) -> None:
        self.history_repo = history_repo

    def list_user_history(self, db: Session, user_id: int, page: int, limit: int) -> PaginatedHistorySchema:
        rows, total = self.history_repo.list_for_user(db, user_id=user_id, page=page, limit=limit)
        items = [
            HistoryItemSchema(
                id=row.id,
                word_id=row.word_id,
                word=row.word_entry.word,
                phonetic=row.word_entry.phonetic,
                audio_url=row.word_entry.audio_url,
                searched_at=row.searched_at,
            )
            for row in rows
            if row.word_entry is not None
        ]
        return PaginatedHistorySchema(items=items, total=total, page=page, limit=limit)

    def delete_history_item(self, db: Session, history_id: int, user_id: int) -> None:
        deleted = self.history_repo.delete_one(db, history_id=history_id, user_id=user_id)
        if not deleted:
            raise AppError(
                status_code=404,
                code="HISTORY_NOT_FOUND",
                message="Search history entry not found.",
            )

    def clear_history(self, db: Session, user_id: int) -> int:
        return self.history_repo.clear_for_user(db, user_id=user_id)
