"""Input sanitization and validation helpers for dictionary lookups."""
import re
from app.middleware.errors import AppError

_VALID_WORD_RE = re.compile(r"^[a-zA-Z][a-zA-Z\s'-]{0,79}$")


def sanitize_word(raw_word: str) -> str:
    """Validate and normalize a user-supplied English search term."""
    if raw_word is None:
        raise AppError(status_code=422, code="EMPTY_SEARCH_INPUT", message="Please enter a word to search.")
    cleaned = " ".join(raw_word.strip().split())
    if not cleaned:
        raise AppError(status_code=422, code="EMPTY_SEARCH_INPUT", message="Please enter a word to search.")
    if len(cleaned) > 80 or not _VALID_WORD_RE.match(cleaned):
        raise AppError(
            status_code=422,
            code="INVALID_WORD",
            message="Search term must contain only English letters, spaces, hyphens, or apostrophes.",
        )
    return cleaned.lower()
