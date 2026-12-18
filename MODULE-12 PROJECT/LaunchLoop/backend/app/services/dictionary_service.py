"""Dictionary lookup, normalization, caching, and external API integration service."""
from typing import Any
import httpx
from sqlalchemy.orm import Session
from app.config import get_settings
from app.middleware.errors import AppError
from app.models.user import User
from app.models.word import Word
from app.repositories.cache_repository import CacheRepository
from app.repositories.history_repository import HistoryRepository
from app.repositories.word_repository import WordRepository
from app.schemas.word import DefinitionSchema, MeaningSchema, RelatedWordsSchema, WordDetailSchema
from app.services.audio_service import AudioService
from app.utils.sanitize import sanitize_word


def _dedupe_preserve_order(items: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        cleaned = str(item or "").strip()
        lowered = cleaned.lower()
        if cleaned and lowered not in seen:
            seen.add(lowered)
            result.append(cleaned)
    return result


class DictionaryService:
    def __init__(
        self,
        word_repo: WordRepository,
        cache_repo: CacheRepository,
        history_repo: HistoryRepository,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.word_repo = word_repo
        self.cache_repo = cache_repo
        self.history_repo = history_repo
        self.http_client = http_client

    async def lookup_word(
        self,
        db: Session,
        raw_word: str,
        user: User | None = None,
        record_history: bool = True,
    ) -> WordDetailSchema:
        clean_word = sanitize_word(raw_word)

        existing_word = self.word_repo.get_by_word(db, clean_word)
        valid_cache = self.cache_repo.get_valid(db, clean_word)
        if existing_word and valid_cache:
            if user and record_history:
                self.history_repo.upsert_history(db, user.id, existing_word.id)
            return self.to_word_schema(existing_word, cached=True)

        try:
            raw_entries = await self._fetch_from_external_api(clean_word)
        except AppError:
            if existing_word:
                if user and record_history:
                    self.history_repo.upsert_history(db, user.id, existing_word.id)
                return self.to_word_schema(existing_word, cached=True)
            raise

        normalized = self.normalize_external_entries(clean_word, raw_entries)
        saved_word = self.word_repo.save_normalized_word(
            db=db,
            word=normalized["word"],
            phonetic=normalized["phonetic"],
            audio_url=normalized["audio_url"],
            source=normalized["source"],
            meanings_data=normalized["meanings"],
            raw_payload=raw_entries,
        )
        self.cache_repo.upsert(
            db=db,
            search_term=clean_word,
            payload=raw_entries,
            ttl_hours=get_settings().api_cache_ttl_hours,
        )
        if user and record_history:
            self.history_repo.upsert_history(db, user.id, saved_word.id)

        return self.to_word_schema(saved_word, cached=False)

    async def get_related_words(
        self,
        db: Session,
        raw_word: str,
        user: User | None = None,
    ) -> RelatedWordsSchema:
        detail = await self.lookup_word(db=db, raw_word=raw_word, user=user, record_history=False)
        return RelatedWordsSchema(word=detail.word, synonyms=detail.synonyms, antonyms=detail.antonyms)

    async def _fetch_from_external_api(self, clean_word: str) -> list[dict[str, Any]]:
        settings = get_settings()
        url = f"{settings.dictionary_api_base_url.rstrip('/')}/{clean_word}"
        attempts = max(1, settings.external_api_retries + 1)
        last_error: AppError | None = None

        async def _request_once(client: httpx.AsyncClient) -> httpx.Response:
            return await client.get(url, timeout=settings.external_api_timeout_seconds)

        for attempt in range(attempts):
            try:
                if self.http_client is not None:
                    response = await _request_once(self.http_client)
                else:
                    async with httpx.AsyncClient() as client:
                        response = await _request_once(client)

                if response.status_code == 404:
                    raise AppError(
                        status_code=404,
                        code="WORD_NOT_FOUND",
                        message=f"The requested word '{clean_word}' was not found.",
                    )
                if response.status_code == 429:
                    raise AppError(
                        status_code=429,
                        code="EXTERNAL_API_RATE_LIMIT",
                        message="Dictionary service rate limit reached. Please try again in a moment.",
                    )
                if response.status_code >= 500:
                    last_error = AppError(
                        status_code=502,
                        code="EXTERNAL_API_ERROR",
                        message="The external dictionary service returned an error.",
                    )
                    if attempt < attempts - 1:
                        continue
                    raise last_error
                if response.status_code >= 400:
                    raise AppError(
                        status_code=502,
                        code="EXTERNAL_API_ERROR",
                        message="The external dictionary service could not process this lookup.",
                    )

                try:
                    payload = response.json()
                except ValueError as exc:
                    raise AppError(
                        status_code=502,
                        code="INVALID_EXTERNAL_RESPONSE",
                        message="The external dictionary service returned invalid JSON.",
                    ) from exc

                if not isinstance(payload, list) or not payload:
                    raise AppError(
                        status_code=404,
                        code="WORD_NOT_FOUND",
                        message=f"The requested word '{clean_word}' was not found.",
                    )
                return payload
            except httpx.TimeoutException as exc:
                last_error = AppError(
                    status_code=504,
                    code="EXTERNAL_API_TIMEOUT",
                    message="The dictionary lookup timed out. Please try again.",
                )
                if attempt < attempts - 1:
                    continue
                raise last_error from exc
            except httpx.RequestError as exc:
                last_error = AppError(
                    status_code=502,
                    code="EXTERNAL_API_ERROR",
                    message="Could not connect to the external dictionary service.",
                )
                if attempt < attempts - 1:
                    continue
                raise last_error from exc

        raise last_error or AppError(
            status_code=502,
            code="EXTERNAL_API_ERROR",
            message="The external dictionary service is unavailable.",
        )

    @staticmethod
    def normalize_external_entries(clean_word: str, entries: list[dict[str, Any]]) -> dict[str, Any]:
        first_entry = entries[0] if entries else {}
        if not isinstance(first_entry, dict):
            raise AppError(
                status_code=502,
                code="INVALID_EXTERNAL_RESPONSE",
                message="Unexpected dictionary entry format received.",
            )

        phonetic = AudioService.extract_phonetic_text(entries)
        audio_url = AudioService.extract_audio_url(entries)
        source_urls = first_entry.get("sourceUrls") or []
        source = str(source_urls[0]).strip() if source_urls else "https://api.dictionaryapi.dev"

        grouped_meanings: dict[str, list[dict[str, Any]]] = {}
        for entry in entries:
            for meaning in entry.get("meanings", []) or []:
                pos = str(meaning.get("partOfSpeech") or "unknown").strip().lower()
                meaning_syns = [str(s) for s in (meaning.get("synonyms") or [])]
                meaning_ants = [str(a) for a in (meaning.get("antonyms") or [])]
                raw_defs = meaning.get("definitions") or []

                defs_bucket = grouped_meanings.setdefault(pos, [])
                for idx, raw_def in enumerate(raw_defs):
                    def_text = str(raw_def.get("definition") or "").strip()
                    if not def_text:
                        continue
                    example_raw = raw_def.get("example")
                    example_text = str(example_raw).strip() if example_raw else None
                    def_syns = [str(s) for s in (raw_def.get("synonyms") or [])]
                    def_ants = [str(a) for a in (raw_def.get("antonyms") or [])]
                    if idx == 0:
                        def_syns = meaning_syns + def_syns
                        def_ants = meaning_ants + def_ants
                    defs_bucket.append(
                        {
                            "definition": def_text,
                            "example": example_text or None,
                            "synonyms": _dedupe_preserve_order(def_syns),
                            "antonyms": _dedupe_preserve_order(def_ants),
                        }
                    )

        meanings_list = [
            {"part_of_speech": pos, "definitions": defs}
            for pos, defs in grouped_meanings.items()
            if defs
        ]

        return {
            "word": str(first_entry.get("word") or clean_word).strip().lower() or clean_word,
            "phonetic": phonetic,
            "audio_url": audio_url,
            "source": source,
            "meanings": meanings_list,
        }

    @staticmethod
    def to_word_schema(word_obj: Word, cached: bool = False) -> WordDetailSchema:
        meanings_schema: list[MeaningSchema] = []
        all_synonyms: list[str] = []
        all_antonyms: list[str] = []

        for meaning in word_obj.meanings:
            def_schemas: list[DefinitionSchema] = []
            for definition in meaning.definitions:
                syns = _dedupe_preserve_order([s.synonym_word for s in definition.synonyms])
                ants = _dedupe_preserve_order([a.antonym_word for a in definition.antonyms])
                all_synonyms.extend(syns)
                all_antonyms.extend(ants)
                def_schemas.append(
                    DefinitionSchema(
                        id=definition.id,
                        definition=definition.definition_text,
                        example=definition.example_text,
                        synonyms=syns,
                        antonyms=ants,
                    )
                )
            meanings_schema.append(
                MeaningSchema(
                    id=meaning.id,
                    part_of_speech=meaning.part_of_speech,
                    definitions=def_schemas,
                )
            )

        return WordDetailSchema(
            id=word_obj.id,
            word=word_obj.word,
            phonetic=word_obj.phonetic,
            audio_url=word_obj.audio_url,
            source=word_obj.source,
            updated_at=word_obj.updated_at,
            cached=cached,
            meanings=meanings_schema,
            synonyms=_dedupe_preserve_order(all_synonyms),
            antonyms=_dedupe_preserve_order(all_antonyms),
        )
