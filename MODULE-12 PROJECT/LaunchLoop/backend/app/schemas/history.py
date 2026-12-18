"""Search history schemas."""
from datetime import datetime
from pydantic import BaseModel


class HistoryItemSchema(BaseModel):
    id: int
    word_id: int
    word: str
    phonetic: str | None = None
    audio_url: str | None = None
    searched_at: datetime


class PaginatedHistorySchema(BaseModel):
    items: list[HistoryItemSchema]
    total: int
    page: int
    limit: int
