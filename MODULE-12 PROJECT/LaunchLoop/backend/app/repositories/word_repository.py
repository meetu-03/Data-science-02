"""Word repository for normalized dictionary persistence."""
from typing import Any
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload
from app.models.definition import Antonym, Definition, Synonym
from app.models.meaning import Meaning
from app.models.word import Word, utc_now


class WordRepository:
    def get_by_word(self, db: Session, word: str) -> Word | None:
        stmt = (
            select(Word)
            .where(Word.word == word.lower())
            .options(
                selectinload(Word.meanings)
                .selectinload(Meaning.definitions)
                .selectinload(Definition.synonyms),
                selectinload(Word.meanings)
                .selectinload(Meaning.definitions)
                .selectinload(Definition.antonyms),
            )
        )
        return db.scalar(stmt)

    def get_by_id(self, db: Session, word_id: int) -> Word | None:
        return db.get(Word, word_id)

    def save_normalized_word(
        self,
        db: Session,
        word: str,
        phonetic: str | None,
        audio_url: str | None,
        source: str,
        meanings_data: list[dict[str, Any]],
        raw_payload: Any,
    ) -> Word:
        existing = self.get_by_word(db, word)
        if existing:
            existing.phonetic = phonetic
            existing.audio_url = audio_url
            existing.source = source
            existing.raw_payload = raw_payload
            existing.updated_at = utc_now()
            existing.meanings.clear()
            db.flush()
            word_obj = existing
        else:
            word_obj = Word(
                word=word.lower(),
                phonetic=phonetic,
                audio_url=audio_url,
                source=source,
                raw_payload=raw_payload,
            )
            db.add(word_obj)
            db.flush()

        for meaning_item in meanings_data:
            meaning_obj = Meaning(
                word_id=word_obj.id,
                part_of_speech=meaning_item["part_of_speech"],
            )
            db.add(meaning_obj)
            db.flush()

            for def_item in meaning_item.get("definitions", []):
                def_obj = Definition(
                    meaning_id=meaning_obj.id,
                    definition_text=def_item["definition"],
                    example_text=def_item.get("example"),
                )
                db.add(def_obj)
                db.flush()

                for syn in def_item.get("synonyms", []):
                    db.add(Synonym(definition_id=def_obj.id, synonym_word=syn))
                for ant in def_item.get("antonyms", []):
                    db.add(Antonym(definition_id=def_obj.id, antonym_word=ant))

        db.commit()
        return self.get_by_word(db, word) or word_obj

    def list_paginated(self, db: Session, page: int, limit: int) -> tuple[list[Word], int]:
        total = db.scalar(select(func.count(Word.id))) or 0
        offset = (page - 1) * limit
        items = list(
            db.scalars(select(Word).order_by(Word.updated_at.desc(), Word.id.desc()).offset(offset).limit(limit)).all()
        )
        return items, int(total)

    def delete_by_id(self, db: Session, word_id: int) -> bool:
        word_obj = db.get(Word, word_id)
        if not word_obj:
            return False
        db.delete(word_obj)
        db.commit()
        return True
