
from __future__ import annotations

import logging
from dataclasses import asdict

from domain.entities import ProgressEntry
from infrastructure.json_storage import paths
from infrastructure.json_storage.json_file_io import atomic_write_json, read_json_with_recovery

logger = logging.getLogger("fityar.repo.progress")


class ProgressRepository:

    def _load_raw(self, user_id: str) -> list[dict]:
        return read_json_with_recovery(paths.progress_path(user_id), default=[])

    def list_entries(self, user_id: str) -> list[ProgressEntry]:
        raw_list = self._load_raw(user_id)
        entries = []
        for raw in raw_list:
            try:
                entries.append(ProgressEntry(**raw))
            except (KeyError, TypeError) as exc:
                logger.warning("Skipping malformed progress entry for %s: %s", user_id, exc)
        return sorted(entries, key=lambda e: e.date)

    def add_entry(self, user_id: str, entry: ProgressEntry) -> None:
        raw_list = self._load_raw(user_id)
        raw_list.append(asdict(entry))
        atomic_write_json(paths.progress_path(user_id), raw_list)
        logger.info("Added progress entry %s for user %s", entry.entry_id, user_id)

    def update_entry(self, user_id: str, entry: ProgressEntry) -> None:
        raw_list = self._load_raw(user_id)
        for i, raw in enumerate(raw_list):
            if raw.get("entry_id") == entry.entry_id:
                raw_list[i] = asdict(entry)
                break
        atomic_write_json(paths.progress_path(user_id), raw_list)
