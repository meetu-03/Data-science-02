"""Normalized dictionary word schemas."""
from datetime import datetime
from pydantic import BaseModel, Field


class WordSearchRequest(BaseModel):
    word: str = Field(min_length=1, max_length=100)


class DefinitionSchema(BaseModel):
    id: int | None = None
    definition: str
    example: str | None = None
    synonyms: list[str] = []
    antonyms: list[str] = []


class MeaningSchema(BaseModel):
    id: int | None = None
    part_of_speech: str
    definitions: list[DefinitionSchema] = []


class WordDetailSchema(BaseModel):
    id: int
    word: str
    phonetic: str | None = None
    audio_url: str | None = None
    source: str
    updated_at: datetime
    cached: bool = False
    meanings: list[MeaningSchema] = []
    synonyms: list[str] = []
    antonyms: list[str] = []


class RelatedWordsSchema(BaseModel):
    word: str
    synonyms: list[str] = []
    antonyms: list[str] = []
