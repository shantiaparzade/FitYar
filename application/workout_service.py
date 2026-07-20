
from __future__ import annotations

import json
import logging

from domain.entities import WorkoutPlan, Exercise, UserProfile, FitnessGoal, ExperienceLevel
from domain.exercise_catalog import get_catalog_for_level
from infrastructure.ai.groq_client import GroqClient, AIServiceError, ChatTurn
from infrastructure.ai.prompts import build_workout_prompt
from infrastructure.json_storage.workout_repository import WorkoutRepository

logger = logging.getLogger("fityar.app.workout")


class WorkoutGeneratorService:

    def __init__(self, groq_client: GroqClient, workout_repo: WorkoutRepository):
        self._groq = groq_client
        self._repo = workout_repo

    def generate_plan(self, profile: UserProfile, goal: FitnessGoal) -> tuple[WorkoutPlan, bool]:
        if self._groq.is_configured():
            try:
                plan = self._generate_via_ai(profile, goal)
                self._repo.save_plan(profile.user_id, plan)
                return plan, True
            except (AIServiceError, ValueError, KeyError) as exc:
                logger.warning("AI workout generation failed, falling back: %s", exc)

        plan = self._generate_fallback(profile, goal)
        self._repo.save_plan(profile.user_id, plan)
        return plan, False

    def _generate_via_ai(self, profile: UserProfile, goal: FitnessGoal) -> WorkoutPlan:
        messages = build_workout_prompt(profile, goal)
        turns = [ChatTurn(role=m["role"], content=m["content"]) for m in messages]
        raw_response = self._groq.chat(turns, temperature=0.6, max_tokens=1200)
        data = self._parse_json_response(raw_response)

        plan = WorkoutPlan.new(goal=goal, experience_level=profile.experience_level)
        plan.warm_up = [Exercise(**e) for e in data.get("warm_up", [])]
        plan.main_exercises = [Exercise(**e) for e in data.get("main_exercises", [])]
        plan.progression_strategy = data.get("progression_strategy", "")

        if not plan.main_exercises:
            raise ValueError("AI response had no main exercises.")
        return plan

    @staticmethod
    def _parse_json_response(raw_response: str) -> dict:
        cleaned = raw_response.strip()
        if cleaned.startswith("```"):
            cleaned = cleaned.strip("`")
            if cleaned.lower().startswith("json"):
                cleaned = cleaned[4:]
        return json.loads(cleaned)

    @staticmethod
    def _generate_fallback(profile: UserProfile, goal: FitnessGoal) -> WorkoutPlan:
        catalog = get_catalog_for_level(profile.experience_level)
        plan = WorkoutPlan.new(goal=goal, experience_level=profile.experience_level)

        plan.warm_up = WorkoutGeneratorService._generic_warm_up()
        for template in catalog:
            plan.main_exercises.append(Exercise(
                name=template.name,
                sets=template.default_sets,
                reps=template.default_reps,
                rest_seconds=template.default_rest_seconds,
                notes=f"Targets {template.muscle_focus}",
            ))

        plan.progression_strategy = (
            "Increase reps by 1-2 per set each week once you can complete all "
            "sets with good form. When you consistently hit the top of the rep "
            "range, move to the next difficulty tier of each exercise."
        )
        plan.notes = "Generated from the local exercise catalog (AI was unavailable)."
        return plan

    @staticmethod
    def _generic_warm_up() -> list[Exercise]:
        return [
            Exercise(name="Jumping Jacks", sets=1, reps="60s", rest_seconds=20,
                     notes="General cardio warm-up"),
            Exercise(name="Arm Circles", sets=1, reps="30s each direction", rest_seconds=10,
                     notes="Shoulder mobility"),
            Exercise(name="Bodyweight Squat (light)", sets=1, reps="10-12", rest_seconds=20,
                     notes="Lower body activation"),
        ]
