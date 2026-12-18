"""API response cache repository."""
from datetime import datetime, timedelta, timezone
from typing import Any
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.history import ApiCache, utc_now


class CacheRepository:
    def get_valid(self, db: Session, search_term: str) -> ApiCache | None:
        entry = db.scalar(select(ApiCache).where(ApiCache.search_term == search_term.lower()))
        if not entry:
            return None
        expires_at = entry.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if expires_at <= datetime.now(timezone.utc):
            return None
        return entry

    def upsert(self, db: Session, search_term: str, payload: Any, ttl_hours: int) -> ApiCache:
        expires_at = utc_now() + timedelta(hours=ttl_hours)
        entry = db.scalar(select(ApiCache).where(ApiCache.search_term == search_term.lower()))
        if entry:
            entry.response_payload = payload
            entry.expires_at = expires_at
            entry.created_at = utc_now()
        else:
            entry = ApiCache(
                search_term=search_term.lower(),
                response_payload=payload,
                expires_at=expires_at,
            )
            db.add(entry)
        db.commit()
        db.refresh(entry)
        return entry
