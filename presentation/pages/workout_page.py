
from __future__ import annotations

import flet as ft

from domain.entities import FitnessGoal
from application.container import AppContainer
from infrastructure.ai.groq_client import AIServiceError
from presentation import theme
from presentation.session_state import SessionState


def build_workout_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user

    goal_dropdown = ft.Dropdown(
        label="Goal for this plan", value=user.primary_goal.value, width=300,
        border_color=theme.BORDER_SUBTLE, color=theme.TEXT_PRIMARY,
        options=[ft.dropdown.Option(g.value, g.value.replace("_", " ").title()) for g in FitnessGoal],
    )

    result_column = ft.Column(spacing=12)
    status_text = ft.Text("", size=13)
    loading = ft.ProgressRing(width=20, height=20, visible=False, color=theme.ACCENT_PRIMARY)

    def render_plan(plan, used_ai: bool) -> None:
        result_column.controls.clear()

        if not used_ai:
            result_column.controls.append(
                ft.Container(
                    content=ft.Row(
                        [ft.Icon(ft.Icons.INFO_OUTLINE, color=theme.ACCENT_WARNING, size=18),
                         ft.Text("AI was unavailable, so this plan was built from the local "
                                  "exercise catalog instead.", color=theme.TEXT_SECONDARY, size=12)],
                        spacing=8,
                    ),
                    bgcolor="#2a2410", padding=12, border_radius=8,
                )
            )

        def exercise_row(ex) -> ft.Row:
            return ft.Row(
                [
                    ft.Text(ex.name, color=theme.TEXT_PRIMARY, size=14, width=220),
                    ft.Text(f"{ex.sets} sets", color=theme.TEXT_SECONDARY, size=13, width=70),
                    ft.Text(ex.reps, color=theme.TEXT_SECONDARY, size=13, width=110),
                    ft.Text(f"Rest {ex.rest_seconds}s", color=theme.TEXT_SECONDARY, size=13),
                ],
                spacing=12,
            )

        if plan.warm_up:
            result_column.controls.append(theme.section_title("Warm-Up"))
            for ex in plan.warm_up:
                result_column.controls.append(exercise_row(ex))
            result_column.controls.append(ft.Divider(color=theme.BORDER_SUBTLE))

        result_column.controls.append(theme.section_title("Main Exercises"))
        for ex in plan.main_exercises:
            result_column.controls.append(exercise_row(ex))

        if plan.progression_strategy:
            result_column.controls.append(ft.Container(height=8))
            result_column.controls.append(theme.section_title("Progression Strategy"))
            result_column.controls.append(
                ft.Text(plan.progression_strategy, color=theme.TEXT_SECONDARY, size=13))

        export_button = theme.secondary_button(
            "Export as PDF", lambda e: export_pdf(plan), icon=ft.Icons.PICTURE_AS_PDF_OUTLINED)
        result_column.controls.append(ft.Container(height=12))
        result_column.controls.append(export_button)

        page.update()

    def export_pdf(plan) -> None:
        path = container.pdf_service.export_workout_plan(user.user_id, user, plan)
        status_text.value = f"Saved to {path}"
        status_text.color = theme.ACCENT_SECONDARY
        page.update()

    def generate(e=None) -> None:
        status_text.value = ""
        loading.visible = True
        page.update()
        try:
            goal = FitnessGoal(goal_dropdown.value)
            plan, used_ai = container.workout_service.generate_plan(user, goal)
            render_plan(plan, used_ai)
        except AIServiceError as exc:
            status_text.value = str(exc)
            status_text.color = theme.ACCENT_ERROR
        finally:
            loading.visible = False
            page.update()

    # Show the latest existing plan on load, if any.
    existing = container.workout_repo.latest_plan(user.user_id)
    if existing:
        render_plan(existing, used_ai=True)

    controls_row = ft.Row(
        [goal_dropdown, theme.primary_button("Generate plan", generate, icon=ft.Icons.AUTO_AWESOME),
         loading],
        spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    results_card = theme.glass_card(result_column, padding=28)

    return ft.Column(
        [
            theme.page_title("Workout Generator"),
            ft.Text("Generate a personalized calisthenics program based on your profile.",
                     color=theme.TEXT_SECONDARY, size=14),
            ft.Container(height=16),
            controls_row,
            status_text,
            ft.Container(height=16),
            results_card,
        ],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
