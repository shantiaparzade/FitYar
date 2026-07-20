
from __future__ import annotations

import logging
from dataclasses import asdict

from domain.entities import Goal, Milestone, FitnessGoal
from infrastructure.json_storage import paths
from infrastructure.json_storage.json_file_io import atomic_write_json, read_json_with_recovery

logger = logging.getLogger("fityar.repo.goal")


class GoalRepository:

    def _load_raw(self, user_id: str) -> list[dict]:
        return read_json_with_recovery(paths.goals_path(user_id), default=[])

    def list_goals(self, user_id: str, active_only: bool = False) -> list[Goal]:
        raw_list = self._load_raw(user_id)
        goals = []
        for raw in raw_list:
            try:
                goal = self._from_dict(raw)
                if not active_only or goal.is_active:
                    goals.append(goal)
            except (KeyError, ValueError) as exc:
                logger.warning("Skipping malformed goal for %s: %s", user_id, exc)
        return goals

    def save_goal(self, user_id: str, goal: Goal) -> None:
        raw_list = self._load_raw(user_id)
        new_dict = self._to_dict(goal)
        replaced = False
        for i, raw in enumerate(raw_list):
            if raw.get("goal_id") == goal.goal_id:
                raw_list[i] = new_dict
                replaced = True
                break
        if not replaced:
            raw_list.append(new_dict)
        atomic_write_json(paths.goals_path(user_id), raw_list)
        logger.info("Saved goal %s for user %s", goal.goal_id, user_id)

    @staticmethod
    def _to_dict(goal: Goal) -> dict:
        d = asdict(goal)
        d["goal_type"] = goal.goal_type.value
        return d

    @staticmethod
    def _from_dict(raw: dict) -> Goal:
        return Goal(
            goal_id=raw["goal_id"],
            description=raw["description"],
            goal_type=FitnessGoal(raw["goal_type"]),
            target_value=raw.get("target_value"),
            start_value=raw.get("start_value"),
            target_date=raw.get("target_date"),
            created_at=raw.get("created_at", ""),
            milestones=[Milestone(**m) for m in raw.get("milestones", [])],
            is_active=raw.get("is_active", True),
            schema_version=raw.get("schema_version", 1),
        )
