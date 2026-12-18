"""Export all ORM models for SQLAlchemy and Alembic discovery."""
from app.models.definition import Antonym, Definition, Synonym
from app.models.history import ApiCache, SearchHistory
from app.models.meaning import Meaning
from app.models.user import User
from app.models.word import Word

__all__ = [
    "Antonym",
    "ApiCache",
    "Definition",
    "Meaning",
    "SearchHistory",
    "Synonym",
    "User",
    "Word",
]
