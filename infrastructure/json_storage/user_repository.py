
from __future__ import annotations

import logging
import uuid
from dataclasses import asdict
from typing import Optional

from domain.entities import UserProfile, ExperienceLevel, ActivityLevel, FitnessGoal, Sex
from infrastructure.json_storage import paths
from infrastructure.json_storage.json_file_io import atomic_write_json, read_json_with_recovery
from infrastructure.security.password_hashing import hash_password, verify_password

logger = logging.getLogger("fityar.repo.user")


class UsernameTakenError(Exception):
    pass


class UserRepository:

    def _load_index(self) -> dict:
        return read_json_with_recovery(paths.users_index_path(), default={})

    def _save_index(self, index: dict) -> None:
        atomic_write_json(paths.users_index_path(), index)

    def username_exists(self, username: str) -> bool:
        index = self._load_index()
        return username.lower() in index

    def register(self, username: str, plain_password: str, full_name: str = "") -> UserProfile:
        username_key = username.lower()
        if self.username_exists(username_key):
            raise UsernameTakenError(f"Username '{username}' is already taken.")

        user_id = uuid.uuid4().hex[:12]
        paths.ensure_user_tree(user_id)

        profile = UserProfile(
            user_id=user_id,
            username=username,
            password_hash=hash_password(plain_password),
            full_name=full_name,
        )
        self.save_profile(profile)

        index = self._load_index()
        index[username_key] = user_id
        self._save_index(index)

        logger.info("Registered new user: %s (%s)", username, user_id)
        return profile

    def authenticate(self, username: str, plain_password: str) -> Optional[UserProfile]:
        index = self._load_index()
        user_id = index.get(username.lower())
        if not user_id:
            return None

        profile = self.load_profile(user_id)
        if profile is None:
            return None

        if verify_password(plain_password, profile.password_hash):
            return profile
        return None

    def load_profile(self, user_id: str) -> Optional[UserProfile]:
        raw = read_json_with_recovery(paths.profile_path(user_id), default=None)
        if raw is None:
            return None
        try:
            return UserProfile(
                user_id=raw["user_id"],
                username=raw["username"],
                password_hash=raw["password_hash"],
                full_name=raw.get("full_name", ""),
                age=raw.get("age"),
                sex=Sex(raw.get("sex", Sex.UNSPECIFIED.value)),
                height_cm=raw.get("height_cm"),
                weight_kg=raw.get("weight_kg"),
                experience_level=ExperienceLevel(raw.get("experience_level", ExperienceLevel.BEGINNER.value)),
                activity_level=ActivityLevel(raw.get("activity_level", ActivityLevel.MODERATE.value)),
                primary_goal=FitnessGoal(raw.get("primary_goal", FitnessGoal.GENERAL_FITNESS.value)),
                training_days_per_week=raw.get("training_days_per_week", 3),
                created_at=raw.get("created_at", ""),
                updated_at=raw.get("updated_at", ""),
                schema_version=raw.get("schema_version", 1),
            )
        except (KeyError, ValueError) as exc:
            logger.error("Malformed profile for %s: %s", user_id, exc)
            return None

    def save_profile(self, profile: UserProfile) -> None:
        data = asdict(profile)
        # Enums need to be serialized as their .value, not repr
        data["sex"] = profile.sex.value
        data["experience_level"] = profile.experience_level.value
        data["activity_level"] = profile.activity_level.value
        data["primary_goal"] = profile.primary_goal.value
        atomic_write_json(paths.profile_path(profile.user_id), data)
