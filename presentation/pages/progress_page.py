
from __future__ import annotations

import flet as ft

from domain.entities import FitnessGoal
from application.container import AppContainer
from presentation import theme
from presentation.session_state import SessionState


def build_progress_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user

    # -- Goal creation form -------------------------------------------------

    goal_desc_field = theme.labeled_field("Goal description (e.g. 'Learn Muscle-Up')", width=380)
    goal_type_dropdown = ft.Dropdown(
        label="Goal type", value=FitnessGoal.GENERAL_FITNESS.value, width=240,
        border_color=theme.BORDER_SUBTLE, color=theme.TEXT_PRIMARY,
        options=[ft.dropdown.Option(g.value, g.value.replace("_", " ").title()) for g in FitnessGoal],
    )
    target_value_field = theme.labeled_field("Target value (optional, e.g. target weight)", width=240)
    start_value_field = theme.labeled_field("Start value (optional)", width=240)
    target_date_field = theme.labeled_field("Target date (YYYY-MM-DD, optional)", width=200)

    goals_column = ft.Column(spacing=12)

    def render_goals() -> None:
        goals_column.controls.clear()
        goals = container.goal_service.list_goals(user.user_id, active_only=True)
        if not goals:
            goals_column.controls.append(
                ft.Text("No active goals yet. Create one above.", color=theme.TEXT_SECONDARY, size=13))
        for g in goals:
            milestone_rows = []
            for m in g.milestones:
                milestone_rows.append(
                    ft.Row(
                        [
                            ft.Checkbox(value=m.completed, on_change=lambda e, gid=g.goal_id, mid=m.milestone_id:
                                         toggle_milestone(gid, mid)),
                            ft.Text(m.description, color=theme.TEXT_SECONDARY, size=13,
                                     style=ft.TextStyle(
                                         decoration=ft.TextDecoration.LINE_THROUGH if m.completed else None)),
                        ],
                        spacing=4,
                    )
                )
            goals_column.controls.append(
                theme.glass_card(
                    ft.Column(
                        [
                            ft.Row(
                                [ft.Text(g.description, size=15, weight=ft.FontWeight.W_600,
                                          color=theme.TEXT_PRIMARY, expand=True),
                                 ft.TextButton("Deactivate", on_click=lambda e, gid=g.goal_id: deactivate(gid),
                                                style=ft.ButtonStyle(color=theme.TEXT_SECONDARY))],
                            ),
                            *milestone_rows,
                        ],
                        spacing=8,
                    ),
                    padding=18,
                )
            )
        page.update()

    def toggle_milestone(goal_id: str, milestone_id: str) -> None:
        container.goal_service.complete_milestone(user.user_id, goal_id, milestone_id)
        render_goals()

    def deactivate(goal_id: str) -> None:
        container.goal_service.deactivate_goal(user.user_id, goal_id)
        render_goals()

    def create_goal(e=None) -> None:
        if not goal_desc_field.value:
            return
        try:
            target_value = float(target_value_field.value) if target_value_field.value else None
            start_value = float(start_value_field.value) if start_value_field.value else None
        except ValueError:
            target_value = None
            start_value = None

        container.goal_service.create_goal(
            user.user_id,
            description=goal_desc_field.value.strip(),
            goal_type=FitnessGoal(goal_type_dropdown.value),
            target_value=target_value,
            start_value=start_value,
            target_date=target_date_field.value.strip() if target_date_field.value else None,
        )
        goal_desc_field.value = ""
        target_value_field.value = ""
        start_value_field.value = ""
        target_date_field.value = ""
        render_goals()

    goal_form = theme.glass_card(
        ft.Column(
            [
                theme.section_title("Set a New Goal"),
                goal_desc_field,
                ft.Row([goal_type_dropdown, target_date_field], spacing=16),
                ft.Row([start_value_field, target_value_field], spacing=16),
                theme.primary_button("Create goal", create_goal, icon=ft.Icons.FLAG),
            ],
            spacing=12,
        ),
        padding=24,
    )

    # -- Progress log form ----------------------------------------------------

    weight_log_field = theme.labeled_field("Current weight (kg, optional)", width=220)
    notes_field = theme.labeled_field("Notes (optional)", width=380)
    log_status = ft.Text("", size=12, color=theme.ACCENT_SECONDARY)

    def log_entry(e=None) -> None:
        try:
            weight = float(weight_log_field.value) if weight_log_field.value else None
        except ValueError:
            weight = None
        container.goal_service.log_progress(user.user_id, weight_kg=weight,
                                              notes=notes_field.value or "")
        weight_log_field.value = ""
        notes_field.value = ""
        log_status.value = "Progress entry saved."
        page.update()

    log_form = theme.glass_card(
        ft.Column(
            [
                theme.section_title("Log Progress"),
                ft.Row([weight_log_field, notes_field], spacing=16),
                ft.Row([theme.primary_button("Save entry", log_entry, icon=ft.Icons.ADD), log_status],
                        spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
            spacing=12,
        ),
        padding=24,
    )

    render_goals()

    return ft.Column(
        [
            theme.page_title("Progress Tracking"),
            ft.Container(height=16),
            goal_form,
            ft.Container(height=20),
            theme.section_title("Active Goals"),
            ft.Container(height=8),
            goals_column,
            ft.Container(height=20),
            log_form,
        ],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
