
from __future__ import annotations

from pathlib import Path

DATA_ROOT = Path(__file__).resolve().parent.parent.parent / "data"
USERS_ROOT = DATA_ROOT / "users"
LOGS_ROOT = DATA_ROOT / "logs"


def user_dir(user_id: str) -> Path:
    return USERS_ROOT / user_id


def profile_path(user_id: str) -> Path:
    return user_dir(user_id) / "profile.json"


def workouts_path(user_id: str) -> Path:
    return user_dir(user_id) / "workouts.json"


def nutrition_path(user_id: str) -> Path:
    return user_dir(user_id) / "nutrition.json"


def goals_path(user_id: str) -> Path:
    return user_dir(user_id) / "goals.json"


def progress_path(user_id: str) -> Path:
    return user_dir(user_id) / "progress.json"


def chat_history_path(user_id: str) -> Path:
    return user_dir(user_id) / "chat_history.json"


def images_dir(user_id: str, category: str) -> Path:
    return user_dir(user_id) / "images" / category


def reports_dir(user_id: str) -> Path:
    return user_dir(user_id) / "reports"


def users_index_path() -> Path:
    return USERS_ROOT / "_index.json"


def ensure_user_tree(user_id: str) -> None:
    for category in ("before", "progress", "after"):
        images_dir(user_id, category).mkdir(parents=True, exist_ok=True)
    reports_dir(user_id).mkdir(parents=True, exist_ok=True)
