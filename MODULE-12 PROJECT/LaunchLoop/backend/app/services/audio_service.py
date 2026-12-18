"""Audio URL extraction and normalization service."""
from typing import Any


class AudioService:
    """Selects and normalizes pronunciation audio URLs from dictionary entries."""

    @staticmethod
    def extract_audio_url(entries: list[dict[str, Any]]) -> str | None:
        for entry in entries:
            for phonetic in entry.get("phonetics", []) or []:
                raw_audio = str(phonetic.get("audio") or "").strip()
                if not raw_audio:
                    continue
                if raw_audio.startswith("//"):
                    return f"https:{raw_audio}"
                if raw_audio.startswith("https://") or raw_audio.startswith("http://"):
                    return raw_audio
        return None

    @staticmethod
    def extract_phonetic_text(entries: list[dict[str, Any]]) -> str | None:
        for entry in entries:
            top_phonetic = str(entry.get("phonetic") or "").strip()
            if top_phonetic:
                return top_phonetic
            for phonetic in entry.get("phonetics", []) or []:
                text = str(phonetic.get("text") or "").strip()
                if text:
                    return text
        return None
