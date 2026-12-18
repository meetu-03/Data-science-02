"""Definition, Synonym, and Antonym ORM models."""
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Definition(Base):
    __tablename__ = "definitions"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    meaning_id: Mapped[int] = mapped_column(
        ForeignKey("meanings.id", ondelete="CASCADE"), index=True, nullable=False
    )
    definition_text: Mapped[str] = mapped_column(Text, nullable=False)
    example_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    meaning = relationship("Meaning", back_populates="definitions")
    synonyms = relationship(
        "Synonym",
        back_populates="definition",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Synonym.id",
    )
    antonyms = relationship(
        "Antonym",
        back_populates="definition",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Antonym.id",
    )


class Synonym(Base):
    __tablename__ = "synonyms"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    definition_id: Mapped[int] = mapped_column(
        ForeignKey("definitions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    synonym_word: Mapped[str] = mapped_column(String(120), index=True, nullable=False)

    definition = relationship("Definition", back_populates="synonyms")


class Antonym(Base):
    __tablename__ = "antonyms"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    definition_id: Mapped[int] = mapped_column(
        ForeignKey("definitions.id", ondelete="CASCADE"), index=True, nullable=False
    )
    antonym_word: Mapped[str] = mapped_column(String(120), index=True, nullable=False)

    definition = relationship("Definition", back_populates="antonyms")
