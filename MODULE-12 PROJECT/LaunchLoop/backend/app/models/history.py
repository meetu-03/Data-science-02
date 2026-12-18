"""SearchHistory and ApiCache ORM models."""
from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey, JSON, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class SearchHistory(Base):
    __tablename__ = "search_history"
    __table_args__ = (UniqueConstraint("user_id", "word_id", name="uq_search_history_user_word"),)

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    word_id: Mapped[int] = mapped_column(
        ForeignKey("words.id", ondelete="CASCADE"), index=True, nullable=False
    )
    searched_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True, nullable=False)

    user = relationship("User", back_populates="search_history")
    word_entry = relationship("Word", back_populates="history_entries")


class ApiCache(Base):
    __tablename__ = "api_cache"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    search_term: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    response_payload: Mapped[dict | list] = mapped_column(JSON, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
