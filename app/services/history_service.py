import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from app.config import settings
from app.models.schemas import HistoryEntry


class HistoryService:
    def __init__(self) -> None:
        self._file = Path(settings.history_file)

    def _load(self) -> list[dict[str, Any]]:
        if not self._file.exists():
            return []
        try:
            with self._file.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    def _save(self, entries: list[dict[str, Any]]) -> None:
        self._file.parent.mkdir(parents=True, exist_ok=True)
        with self._file.open("w", encoding="utf-8") as f:
            json.dump(entries, f, ensure_ascii=False, indent=2, default=str)

    def add(
        self,
        entry_type: Literal["text", "image", "parse"],
        input_preview: str,
        result: dict[str, Any],
    ) -> HistoryEntry:
        entries = self._load()
        entry = HistoryEntry(
            id=str(uuid.uuid4()),
            type=entry_type,
            timestamp=datetime.now(timezone.utc),
            input_preview=input_preview[:200],
            result=result,
        )
        entries.insert(0, entry.model_dump(mode="json"))
        entries = entries[: settings.history_max_entries]
        self._save(entries)
        return entry

    def get_all(self) -> list[HistoryEntry]:
        entries = self._load()
        return [HistoryEntry.model_validate(e) for e in entries]


history_service = HistoryService()
