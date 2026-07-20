
from __future__ import annotations

import json
import logging
import os
import shutil
from pathlib import Path
from typing import Any

logger = logging.getLogger("fityar.storage")


class StorageError(Exception):
    """Raised when a JSON file cannot be read or written even after
    attempting backup recovery."""


def atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.exists():
        backup_path = path.with_suffix(path.suffix + ".bak")
        try:
            shutil.copy2(path, backup_path)
        except OSError as exc:
            logger.warning("Could not create backup for %s: %s", path, exc)

    tmp_path = path.with_suffix(path.suffix + ".tmp")
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(tmp_path, path)  # atomic on Windows & POSIX
    except OSError as exc:
        logger.error("Failed to write %s: %s", path, exc)
        raise StorageError(f"Could not write file: {path}") from exc


def read_json_with_recovery(path: Path, default: Any) -> Any:
    if not path.exists():
        return default

    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Corrupted JSON at %s (%s), attempting backup recovery", path, exc)

    backup_path = path.with_suffix(path.suffix + ".bak")
    if backup_path.exists():
        try:
            with open(backup_path, "r", encoding="utf-8") as f:
                recovered = json.load(f)
            logger.info("Recovered %s from backup", path)
            # Restore the good backup as the primary file.
            atomic_write_json(path, recovered)
            return recovered
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Backup recovery also failed for %s: %s", path, exc)

    logger.error("Could not recover %s; returning default value", path)
    return default
