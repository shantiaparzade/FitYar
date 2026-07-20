
from __future__ import annotations

import flet as ft

from application.container import AppContainer
from presentation import theme
from presentation.session_state import SessionState


def build_dashboard_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user
    latest_workout = container.workout_repo.latest_plan(user.user_id)
    latest_nutrition = container.nutrition_repo.latest_plan(user.user_id)
    active_goals = container.goal_service.list_goals(user.user_id, active_only=True)
    progress_entries = container.goal_service.list_progress(user.user_id)

    greeting = ft.Column(
        [
            theme.page_title(f"Welcome back, {user.full_name or user.username}"),
            ft.Text(
                f"Goal: {user.primary_goal.value.replace('_', ' ').title()}  •  "
                f"Level: {user.experience_level.value.title()}  •  "
                f"{user.training_days_per_week} days/week",
                color=theme.TEXT_SECONDARY, size=14,
            ),
        ],
        spacing=4,
    )

    def stat_card(icon, label, value, accent=theme.ACCENT_PRIMARY) -> ft.Container:
        return theme.glass_card(
            ft.Column(
                [
                    ft.Icon(icon, color=accent, size=22),
                    ft.Text(value, size=20, weight=ft.FontWeight.BOLD, color=theme.TEXT_PRIMARY),
                    ft.Text(label, size=12, color=theme.TEXT_SECONDARY),
                ],
                spacing=6,
            ),
            padding=20,
        )

    workout_summary = (f"{len(latest_workout.main_exercises)} exercises"
                         if latest_workout else "No plan yet")
    nutrition_summary = (f"{latest_nutrition.daily_calories} kcal/day"
                           if latest_nutrition else "Not set up")
    goals_summary = f"{len(active_goals)} active"
    latest_weight = next((e.weight_kg for e in reversed(progress_entries) if e.weight_kg), None)
    weight_summary = f"{latest_weight} kg" if latest_weight else "No entries yet"

    stats_row = ft.Row(
        [
            stat_card(ft.Icons.FITNESS_CENTER, "Current Workout Plan", workout_summary),
            stat_card(ft.Icons.RESTAURANT, "Daily Nutrition Target", nutrition_summary,
                       accent=theme.ACCENT_SECONDARY),
            stat_card(ft.Icons.FLAG, "Active Goals", goals_summary, accent=theme.ACCENT_WARNING),
            stat_card(ft.Icons.MONITOR_WEIGHT, "Latest Weight Log", weight_summary),
        ],
        spacing=16,
        wrap=True,
    )

    goal_rows = []
    for g in active_goals[:4]:
        completed = sum(1 for m in g.milestones if m.completed)
        total = len(g.milestones) or 1
        goal_rows.append(
            ft.Column(
                [
                    ft.Text(g.description, color=theme.TEXT_PRIMARY, size=14),
                    ft.ProgressBar(value=completed / total, color=theme.ACCENT_SECONDARY,
                                    bgcolor=theme.BORDER_SUBTLE, height=6),
                    ft.Text(f"{completed}/{total} milestones", size=11, color=theme.TEXT_SECONDARY),
                ],
                spacing=4,
            )
        )
    if not goal_rows:
        goal_rows = [ft.Text("No active goals yet. Set one from the Progress Tracking page.",
                               color=theme.TEXT_SECONDARY, size=13)]

    goals_card = theme.glass_card(
        ft.Column([theme.section_title("Active Goals"), ft.Container(height=8), *goal_rows], spacing=12)
    )

    api_warning = None
    if not container.groq_client.is_configured():
        api_warning = ft.Container(
            content=ft.Row(
                [ft.Icon(ft.Icons.WARNING_AMBER_ROUNDED, color=theme.ACCENT_WARNING),
                 ft.Text("No Groq API key configured. AI features are disabled until you "
                          "add one in Settings.", color=theme.TEXT_PRIMARY, size=13, expand=True)],
                spacing=10,
            ),
            bgcolor="#2a2410",
            padding=16,
            border_radius=10,
            border=ft.border.all(1, theme.ACCENT_WARNING),
        )

    children = [greeting, ft.Container(height=20)]
    if api_warning:
        children.append(api_warning)
        children.append(ft.Container(height=16))
    children.extend([stats_row, ft.Container(height=20), goals_card])

    return ft.Column(children, scroll=ft.ScrollMode.AUTO, expand=True)
