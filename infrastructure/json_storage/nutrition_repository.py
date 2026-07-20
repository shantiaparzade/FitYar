
from __future__ import annotations

import logging
from dataclasses import asdict

from domain.entities import NutritionPlan
from infrastructure.json_storage import paths
from infrastructure.json_storage.json_file_io import atomic_write_json, read_json_with_recovery

logger = logging.getLogger("fityar.repo.nutrition")


class NutritionRepository:

    def _load_raw(self, user_id: str) -> list[dict]:
        return read_json_with_recovery(paths.nutrition_path(user_id), default=[])

    def list_plans(self, user_id: str) -> list[NutritionPlan]:
        raw_list = self._load_raw(user_id)
        plans = []
        for raw in raw_list:
            try:
                plans.append(NutritionPlan(**raw))
            except (KeyError, TypeError) as exc:
                logger.warning("Skipping malformed nutrition plan for %s: %s", user_id, exc)
        return plans

    def latest_plan(self, user_id: str) -> NutritionPlan | None:
        plans = self.list_plans(user_id)
        return plans[-1] if plans else None

    def save_plan(self, user_id: str, plan: NutritionPlan) -> None:
        raw_list = self._load_raw(user_id)
        raw_list.append(asdict(plan))
        atomic_write_json(paths.nutrition_path(user_id), raw_list)
        logger.info("Saved nutrition plan %s for user %s", plan.plan_id, user_id)
