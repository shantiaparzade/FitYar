
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, date
from enum import Enum
from typing import Optional
import uuid


class ExperienceLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"


class FitnessGoal(str, Enum):
    WEIGHT_LOSS = "weight_loss"
    MUSCLE_GAIN = "muscle_gain"
    ENDURANCE = "endurance"
    MOBILITY_FLEXIBILITY = "mobility_flexibility"
    SKILL_ACQUISITION = "skill_acquisition"  # e.g. learn a muscle-up
    GENERAL_FITNESS = "general_fitness"


class ActivityLevel(str, Enum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very_active"


class Sex(str, Enum):
    MALE = "male"
    FEMALE = "female"
    UNSPECIFIED = "unspecified"


class ImageCategory(str, Enum):
    BEFORE = "before"
    PROGRESS = "progress"
    AFTER = "after"


class ChatRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


def _new_id() -> str:
    return uuid.uuid4().hex[:12]


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")



@dataclass
class UserProfile:
    user_id: str
    username: str
    password_hash: str
    full_name: str = ""
    age: Optional[int] = None
    sex: Sex = Sex.UNSPECIFIED
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    experience_level: ExperienceLevel = ExperienceLevel.BEGINNER
    activity_level: ActivityLevel = ActivityLevel.MODERATE
    primary_goal: FitnessGoal = FitnessGoal.GENERAL_FITNESS
    training_days_per_week: int = 3
    created_at: str = field(default_factory=_now_iso)
    updated_at: str = field(default_factory=_now_iso)
    schema_version: int = 1

    def bmi(self) -> Optional[float]:
        if not self.height_cm or not self.weight_kg:
            return None
        h_m = self.height_cm / 100
        if h_m <= 0:
            return None
        return round(self.weight_kg / (h_m ** 2), 1)



@dataclass
class Exercise:
    name: str
    sets: int
    reps: str  # string to allow "8-12", "30s hold", "AMRAP" etc.
    rest_seconds: int
    notes: str = ""


@dataclass
class WorkoutPlan:
    plan_id: str
    created_at: str
    goal: FitnessGoal
    experience_level: ExperienceLevel
    warm_up: list[Exercise] = field(default_factory=list)
    main_exercises: list[Exercise] = field(default_factory=list)
    progression_strategy: str = ""
    notes: str = ""
    schema_version: int = 1

    @staticmethod
    def new(goal: FitnessGoal, experience_level: ExperienceLevel) -> "WorkoutPlan":
        return WorkoutPlan(
            plan_id=_new_id(),
            created_at=_now_iso(),
            goal=goal,
            experience_level=experience_level,
        )



@dataclass
class NutritionPlan:
    plan_id: str
    created_at: str
    daily_calories: int
    protein_g: int
    carbs_g: int
    fat_g: int
    water_intake_liters: float
    meal_suggestions: list[str] = field(default_factory=list)
    disclaimer: str = (
        "This nutrition guidance is generated for general informational "
        "purposes only and is not medical advice. Consult a registered "
        "dietitian or physician before making significant dietary changes."
    )
    schema_version: int = 1

    @staticmethod
    def new(daily_calories: int, protein_g: int, carbs_g: int, fat_g: int,
             water_intake_liters: float) -> "NutritionPlan":
        return NutritionPlan(
            plan_id=_new_id(),
            created_at=_now_iso(),
            daily_calories=daily_calories,
            protein_g=protein_g,
            carbs_g=carbs_g,
            fat_g=fat_g,
            water_intake_liters=water_intake_liters,
        )



@dataclass
class Milestone:
    milestone_id: str
    description: str
    target_date: Optional[str] = None
    completed: bool = False
    completed_at: Optional[str] = None


@dataclass
class Goal:
    goal_id: str
    description: str
    goal_type: FitnessGoal
    target_value: Optional[float] = None  # e.g. target weight in kg
    start_value: Optional[float] = None
    target_date: Optional[str] = None
    created_at: str = field(default_factory=_now_iso)
    milestones: list[Milestone] = field(default_factory=list)
    is_active: bool = True
    schema_version: int = 1

    @staticmethod
    def new(description: str, goal_type: FitnessGoal, **kwargs) -> "Goal":
        return Goal(goal_id=_new_id(), description=description,
                     goal_type=goal_type, **kwargs)


@dataclass
class ProgressEntry:
    entry_id: str
    date: str
    weight_kg: Optional[float] = None
    notes: str = ""
    image_filenames: list[str] = field(default_factory=list)
    ai_analysis: Optional[str] = None
    schema_version: int = 1

    @staticmethod
    def new(weight_kg: Optional[float] = None, notes: str = "") -> "ProgressEntry":
        return ProgressEntry(
            entry_id=_new_id(),
            date=date.today().isoformat(),
            weight_kg=weight_kg,
            notes=notes,
        )


@dataclass
class BodyImageRecord:
    filename: str
    category: ImageCategory
    uploaded_at: str
    original_size_bytes: int
    stored_size_bytes: int



@dataclass
class ChatMessage:
    message_id: str
    role: ChatRole
    content: str
    timestamp: str = field(default_factory=_now_iso)

    @staticmethod
    def new(role: ChatRole, content: str) -> "ChatMessage":
        return ChatMessage(message_id=_new_id(), role=role, content=content)
