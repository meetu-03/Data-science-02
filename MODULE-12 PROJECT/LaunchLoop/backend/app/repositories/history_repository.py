"""Search history repository."""
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload
from app.models.history import SearchHistory, utc_now


class HistoryRepository:
    def upsert_history(self, db: Session, user_id: int, word_id: int) -> SearchHistory:
        existing = db.scalar(
            select(SearchHistory).where(
                SearchHistory.user_id == user_id,
                SearchHistory.word_id == word_id,
            )
        )
        if existing:
            existing.searched_at = utc_now()
            db.commit()
            db.refresh(existing)
            return existing

        entry = SearchHistory(user_id=user_id, word_id=word_id, searched_at=utc_now())
        db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry

    def list_for_user(self, db: Session, user_id: int, page: int, limit: int) -> tuple[list[SearchHistory], int]:
        total = db.scalar(select(func.count(SearchHistory.id)).where(SearchHistory.user_id == user_id)) or 0
        offset = (page - 1) * limit
        stmt = (
            select(SearchHistory)
            .where(SearchHistory.user_id == user_id)
            .options(joinedload(SearchHistory.word_entry))
            .order_by(SearchHistory.searched_at.desc(), SearchHistory.id.desc())
            .offset(offset)
            .limit(limit)
        )
        items = list(db.scalars(stmt).all())
        return items, int(total)

    def delete_one(self, db: Session, history_id: int, user_id: int) -> bool:
        entry = db.scalar(
            select(SearchHistory).where(SearchHistory.id == history_id, SearchHistory.user_id == user_id)
        )
        if not entry:
            return False
        db.delete(entry)
        db.commit()
        return True

    def clear_for_user(self, db: Session, user_id: int) -> int:
        result = db.execute(delete(SearchHistory).where(SearchHistory.user_id == user_id))
        db.commit()
        return int(result.rowcount or 0)
