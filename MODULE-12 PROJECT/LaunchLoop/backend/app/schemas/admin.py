"""Admin management schemas."""
from datetime import datetime
from pydantic import BaseModel


class AdminUserItem(BaseModel):
    id: int
    name: str
    email: str
    role: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AdminWordItem(BaseModel):
    id: int
    word: str
    phonetic: str | None = None
    audio_url: str | None = None
    source: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedAdminUsers(BaseModel):
    items: list[AdminUserItem]
    total: int
    page: int
    limit: int


class PaginatedAdminWords(BaseModel):
    items: list[AdminWordItem]
    total: int
    page: int
    limit: int
