"""Dictionary word lookup and related words router."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies.auth import get_optional_user
from app.models.user import User
from app.repositories.cache_repository import CacheRepository
from app.repositories.history_repository import HistoryRepository
from app.repositories.word_repository import WordRepository
from app.schemas.word import WordSearchRequest
from app.services.dictionary_service import DictionaryService
from app.utils.response import success_response

router = APIRouter(prefix="/words", tags=["Dictionary"])


def get_dictionary_service() -> DictionaryService:
    return DictionaryService(
        word_repo=WordRepository(),
        cache_repo=CacheRepository(),
        history_repo=HistoryRepository(),
    )


@router.post("/search")
async def search_word(
    payload: WordSearchRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
    dictionary_service: DictionaryService = Depends(get_dictionary_service),
):
    result = await dictionary_service.lookup_word(db=db, raw_word=payload.word, user=current_user, record_history=True)
    return success_response(data=result.model_dump(mode="json"), message="Word lookup completed successfully")


@router.get("/{word}")
async def get_word(
    word: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
    dictionary_service: DictionaryService = Depends(get_dictionary_service),
):
    result = await dictionary_service.lookup_word(db=db, raw_word=word, user=current_user, record_history=True)
    return success_response(data=result.model_dump(mode="json"), message="Word retrieved successfully")


@router.get("/{word}/related")
async def get_related_words(
    word: str,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
    dictionary_service: DictionaryService = Depends(get_dictionary_service),
):
    result = await dictionary_service.get_related_words(db=db, raw_word=word, user=current_user)
    return success_response(data=result.model_dump(mode="json"), message="Related words retrieved successfully")
