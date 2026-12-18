"""Meaning ORM model."""
from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Meaning(Base):
    __tablename__ = "meanings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    word_id: Mapped[int] = mapped_column(
        ForeignKey("words.id", ondelete="CASCADE"), index=True, nullable=False
    )
    part_of_speech: Mapped[str] = mapped_column(String(64), nullable=False)

    word_entry = relationship("Word", back_populates="meanings")
    definitions = relationship(
        "Definition",
        back_populates="meaning",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Definition.id",
    )
