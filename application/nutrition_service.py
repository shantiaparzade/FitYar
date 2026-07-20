
from __future__ import annotations

import json
import logging

from domain.entities import NutritionPlan, UserProfile, Sex, ActivityLevel, FitnessGoal
from infrastructure.ai.groq_client import GroqClient, AIServiceError, ChatTurn
from infrastructure.ai.prompts import build_nutrition_prompt
from infrastructure.json_storage.nutrition_repository import NutritionRepository

logger = logging.getLogger("fityar.app.nutrition")

ACTIVITY_MULTIPLIERS = {
    ActivityLevel.SEDENTARY: 1.2,
    ActivityLevel.LIGHT: 1.375,
    ActivityLevel.MODERATE: 1.55,
    ActivityLevel.ACTIVE: 1.725,
    ActivityLevel.VERY_ACTIVE: 1.9,
}

GOAL_CALORIE_ADJUSTMENT = {
    FitnessGoal.WEIGHT_LOSS: -400,
    FitnessGoal.MUSCLE_GAIN: 300,
    FitnessGoal.ENDURANCE: 0,
    FitnessGoal.MOBILITY_FLEXIBILITY: 0,
    FitnessGoal.SKILL_ACQUISITION: 0,
    FitnessGoal.GENERAL_FITNESS: 0,
}


class NutritionService:

    def __init__(self, groq_client: GroqClient, nutrition_repo: NutritionRepository):
        self._groq = groq_client
        self._repo = nutrition_repo

    def generate_plan(self, profile: UserProfile) -> tuple[NutritionPlan, bool]:
        if self._groq.is_configured():
            try:
                plan = self._generate_via_ai(profile)
                self._repo.save_plan(profile.user_id, plan)
                return plan, True
            except (AIServiceError, ValueError, KeyError) as exc:
                logger.warning("AI nutrition generation failed, falling back: %s", exc)

        plan = self._generate_fallback(profile)
        self._repo.save_plan(profile.user_id, plan)
        return plan, False

    def _generate_via_ai(self, profile: UserProfile) -> NutritionPlan:
        messages = build_nutrition_prompt(profile)
        turns = [ChatTurn(role=m["role"], content=m["content"]) for m in messages]
        raw_response = self._groq.chat(turns, temperature=0.4, max_tokens=600)
        cleaned = raw_response.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
        data = json.loads(cleaned)

        return NutritionPlan.new(
            daily_calories=int(data["daily_calories"]),
            protein_g=int(data["protein_g"]),
            carbs_g=int(data["carbs_g"]),
            fat_g=int(data["fat_g"]),
            water_intake_liters=float(data["water_intake_liters"]),
        ) if not data.get("meal_suggestions") else self._with_meals(data)

    @staticmethod
    def _with_meals(data: dict) -> NutritionPlan:
        plan = NutritionPlan.new(
            daily_calories=int(data["daily_calories"]),
            protein_g=int(data["protein_g"]),
            carbs_g=int(data["carbs_g"]),
            fat_g=int(data["fat_g"]),
            water_intake_liters=float(data["water_intake_liters"]),
        )
        plan.meal_suggestions = list(data.get("meal_suggestions", []))
        return plan

    @staticmethod
    def _generate_fallback(profile: UserProfile) -> NutritionPlan:
        weight = profile.weight_kg or 70.0
        height = profile.height_cm or 170.0
        age = profile.age or 30

        # Mifflin-St Jeor BMR formula
        if profile.sex == Sex.MALE:
            bmr = 10 * weight + 6.25 * height - 5 * age + 5
        elif profile.sex == Sex.FEMALE:
            bmr = 10 * weight + 6.25 * height - 5 * age - 161
        else:
            bmr = 10 * weight + 6.25 * height - 5 * age - 78  # midpoint estimate

        multiplier = ACTIVITY_MULTIPLIERS.get(profile.activity_level, 1.4)
        tdee = bmr * multiplier
        adjustment = GOAL_CALORIE_ADJUSTMENT.get(profile.primary_goal, 0)
        daily_calories = max(1200, int(tdee + adjustment))

        protein_g = int(weight * 1.8)
        fat_g = int((daily_calories * 0.25) / 9)
        carbs_g = max(0, int((daily_calories - protein_g * 4 - fat_g * 9) / 4))

        plan = NutritionPlan.new(
            daily_calories=daily_calories,
            protein_g=protein_g,
            carbs_g=carbs_g,
            fat_g=fat_g,
            water_intake_liters=round(weight * 0.033, 1),
        )
        plan.meal_suggestions = [
            "Protein + complex carbs + vegetables, balanced across 3-4 meals/day.",
            "Include a protein source with every meal to help hit your daily target.",
            "Adjust portions gradually based on weekly progress, not day-to-day fluctuation.",
        ]
        return plan
