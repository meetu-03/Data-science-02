"""Word ORM model."""
from datetime import datetime, timezone
from sqlalchemy import DateTime, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Word(Base):
    __tablename__ = "words"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    word: Mapped[str] = mapped_column(String(120), unique=True, index=True, nullable=False)
    phonetic: Mapped[str | None] = mapped_column(String(120), nullable=True)
    audio_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    source: Mapped[str] = mapped_column(String(255), default="https://api.dictionaryapi.dev", nullable=False)
    raw_payload: Mapped[dict | list | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    meanings = relationship(
        "Meaning",
        back_populates="word_entry",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Meaning.id",
    )
    history_entries = relationship(
        "SearchHistory",
        back_populates="word_entry",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
