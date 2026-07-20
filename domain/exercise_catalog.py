
from __future__ import annotations

from dataclasses import dataclass
from domain.entities import ExperienceLevel


@dataclass(frozen=True)
class ExerciseTemplate:
    name: str
    muscle_focus: str
    default_sets: int
    default_reps: str
    default_rest_seconds: int


EXERCISE_CATALOG: dict[ExperienceLevel, list[ExerciseTemplate]] = {
    ExperienceLevel.BEGINNER: [
        ExerciseTemplate("Wall Push-Up", "chest/triceps", 3, "10-15", 60),
        ExerciseTemplate("Knee Push-Up", "chest/triceps", 3, "8-12", 60),
        ExerciseTemplate("Bodyweight Squat", "legs/glutes", 3, "12-15", 60),
        ExerciseTemplate("Plank", "core", 3, "20-30s hold", 45),
        ExerciseTemplate("Glute Bridge", "glutes/hamstrings", 3, "12-15", 45),
        ExerciseTemplate("Standing Calf Raise", "calves", 3, "15-20", 30),
        ExerciseTemplate("Assisted Lunge", "legs", 3, "10 per leg", 45),
        ExerciseTemplate("Superman Hold", "lower back", 3, "20s hold", 45),
    ],
    ExperienceLevel.INTERMEDIATE: [
        ExerciseTemplate("Push-Up", "chest/triceps", 4, "10-15", 60),
        ExerciseTemplate("Pull-Up", "back/biceps", 4, "5-8", 90),
        ExerciseTemplate("Dips", "triceps/chest", 4, "8-12", 75),
        ExerciseTemplate("Pike Push-Up", "shoulders", 3, "8-10", 60),
        ExerciseTemplate("Bulgarian Split Squat", "legs/glutes", 3, "10 per leg", 60),
        ExerciseTemplate("Hanging Knee Raise", "core", 3, "10-12", 45),
        ExerciseTemplate("Nordic Curl (assisted)", "hamstrings", 3, "6-8", 60),
        ExerciseTemplate("Archer Push-Up", "chest/triceps", 3, "6 per side", 60),
    ],
    ExperienceLevel.ADVANCED: [
        ExerciseTemplate("Muscle-Up", "back/chest/arms", 4, "3-6", 120),
        ExerciseTemplate("Front Lever", "back/core", 4, "10-15s hold", 90),
        ExerciseTemplate("Planche Lean", "shoulders/chest/core", 4, "10-15s hold", 90),
        ExerciseTemplate("Human Flag (progression)", "core/lats", 3, "5-10s hold", 90),
        ExerciseTemplate("One-Arm Push-Up (progression)", "chest/triceps", 3, "4-6 per side", 90),
        ExerciseTemplate("Pistol Squat", "legs", 4, "5-8 per leg", 75),
        ExerciseTemplate("Handstand Push-Up", "shoulders", 4, "3-6", 120),
        ExerciseTemplate("Back Lever", "back/shoulders", 3, "8-12s hold", 90),
    ],
}


def get_catalog_for_level(level: ExperienceLevel) -> list[ExerciseTemplate]:
    return EXERCISE_CATALOG.get(level, [])
