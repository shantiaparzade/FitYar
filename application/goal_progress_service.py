
from __future__ import annotations

import logging

from domain.entities import Goal, Milestone, ProgressEntry, FitnessGoal
from infrastructure.json_storage.goal_repository import GoalRepository
from infrastructure.json_storage.progress_repository import ProgressRepository

logger = logging.getLogger("fityar.app.goals")


class GoalTrackingService:

    def __init__(self, goal_repo: GoalRepository, progress_repo: ProgressRepository):
        self._goal_repo = goal_repo
        self._progress_repo = progress_repo

    def create_goal(self, user_id: str, description: str, goal_type: FitnessGoal,
                     target_value: float | None = None, start_value: float | None = None,
                     target_date: str | None = None, milestone_count: int = 3) -> Goal:
        goal = Goal.new(
            description=description,
            goal_type=goal_type,
            target_value=target_value,
            start_value=start_value,
            target_date=target_date,
        )
        goal.milestones = self._generate_milestones(goal, milestone_count)
        self._goal_repo.save_goal(user_id, goal)
        return goal

    @staticmethod
    def _generate_milestones(goal: Goal, count: int) -> list[Milestone]:
        milestones = []
        if goal.target_value is not None and goal.start_value is not None:
            step = (goal.target_value - goal.start_value) / count
            for i in range(1, count + 1):
                checkpoint = goal.start_value + step * i
                milestones.append(Milestone(
                    milestone_id=f"{goal.goal_id}-m{i}",
                    description=f"Reach {checkpoint:.1f} ({i}/{count})",
                ))
        else:
            for i in range(1, count + 1):
                milestones.append(Milestone(
                    milestone_id=f"{goal.goal_id}-m{i}",
                    description=f"Checkpoint {i} of {count} toward: {goal.description}",
                ))
        return milestones

    def list_goals(self, user_id: str, active_only: bool = False) -> list[Goal]:
        return self._goal_repo.list_goals(user_id, active_only=active_only)

    def complete_milestone(self, user_id: str, goal_id: str, milestone_id: str) -> Goal | None:
        from datetime import datetime
        goals = self._goal_repo.list_goals(user_id)
        for goal in goals:
            if goal.goal_id == goal_id:
                for m in goal.milestones:
                    if m.milestone_id == milestone_id:
                        m.completed = True
                        m.completed_at = datetime.now().isoformat(timespec="seconds")
                self._goal_repo.save_goal(user_id, goal)
                return goal
        return None

    def deactivate_goal(self, user_id: str, goal_id: str) -> None:
        goals = self._goal_repo.list_goals(user_id)
        for goal in goals:
            if goal.goal_id == goal_id:
                goal.is_active = False
                self._goal_repo.save_goal(user_id, goal)
                return


    def log_progress(self, user_id: str, weight_kg: float | None = None,
                      notes: str = "") -> ProgressEntry:
        entry = ProgressEntry.new(weight_kg=weight_kg, notes=notes)
        self._progress_repo.add_entry(user_id, entry)
        return entry

    def list_progress(self, user_id: str) -> list[ProgressEntry]:
        return self._progress_repo.list_entries(user_id)

    def attach_images_to_entry(self, user_id: str, entry: ProgressEntry,
                                 image_filenames: list[str]) -> ProgressEntry:
        entry.image_filenames.extend(image_filenames)
        self._progress_repo.update_entry(user_id, entry)
        return entry

    def attach_ai_analysis(self, user_id: str, entry: ProgressEntry, analysis: str) -> ProgressEntry:
        entry.ai_analysis = analysis
        self._progress_repo.update_entry(user_id, entry)
        return entry
