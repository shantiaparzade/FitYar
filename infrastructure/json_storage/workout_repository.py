
from __future__ import annotations

import logging
from dataclasses import asdict

from domain.entities import WorkoutPlan, Exercise, ExperienceLevel, FitnessGoal
from infrastructure.json_storage import paths
from infrastructure.json_storage.json_file_io import atomic_write_json, read_json_with_recovery

logger = logging.getLogger("fityar.repo.workout")


class WorkoutRepository:

    def _load_raw(self, user_id: str) -> list[dict]:
        return read_json_with_recovery(paths.workouts_path(user_id), default=[])

    def list_plans(self, user_id: str) -> list[WorkoutPlan]:
        raw_list = self._load_raw(user_id)
        plans = []
        for raw in raw_list:
            try:
                plans.append(self._from_dict(raw))
            except (KeyError, ValueError) as exc:
                logger.warning("Skipping malformed workout plan for %s: %s", user_id, exc)
        return plans

    def latest_plan(self, user_id: str) -> WorkoutPlan | None:
        plans = self.list_plans(user_id)
        return plans[-1] if plans else None

    def save_plan(self, user_id: str, plan: WorkoutPlan) -> None:
        raw_list = self._load_raw(user_id)
        raw_list.append(self._to_dict(plan))
        atomic_write_json(paths.workouts_path(user_id), raw_list)
        logger.info("Saved workout plan %s for user %s", plan.plan_id, user_id)

    @staticmethod
    def _to_dict(plan: WorkoutPlan) -> dict:
        d = asdict(plan)
        d["goal"] = plan.goal.value
        d["experience_level"] = plan.experience_level.value
        return d

    @staticmethod
    def _from_dict(raw: dict) -> WorkoutPlan:
        return WorkoutPlan(
            plan_id=raw["plan_id"],
            created_at=raw["created_at"],
            goal=FitnessGoal(raw["goal"]),
            experience_level=ExperienceLevel(raw["experience_level"]),
            warm_up=[Exercise(**e) for e in raw.get("warm_up", [])],
            main_exercises=[Exercise(**e) for e in raw.get("main_exercises", [])],
            progression_strategy=raw.get("progression_strategy", ""),
            notes=raw.get("notes", ""),
            schema_version=raw.get("schema_version", 1),
        )
