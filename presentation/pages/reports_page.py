
from __future__ import annotations

import flet as ft

from application.container import AppContainer
from infrastructure.json_storage import paths
from presentation import theme
from presentation.session_state import SessionState


def build_reports_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user
    status_text = ft.Text("", size=13)

    def list_existing_reports() -> ft.Column:
        reports_dir = paths.reports_dir(user.user_id)
        files = sorted(reports_dir.glob("*.pdf"), reverse=True) if reports_dir.exists() else []
        rows = []
        for f in files:
            rows.append(
                ft.Row(
                    [ft.Icon(ft.Icons.PICTURE_AS_PDF, color=theme.ACCENT_PRIMARY, size=18),
                     ft.Text(f.name, color=theme.TEXT_PRIMARY, size=13, expand=True),
                     ft.Text(f"{f.stat().st_size // 1024} KB", color=theme.TEXT_SECONDARY, size=12)],
                    spacing=10,
                )
            )
        if not rows:
            rows = [ft.Text("No reports generated yet.", color=theme.TEXT_SECONDARY, size=13)]
        return ft.Column(rows, spacing=10)

    reports_list_container = ft.Container(content=list_existing_reports())

    def refresh_list() -> None:
        reports_list_container.content = list_existing_reports()
        page.update()

    def export_workout(e=None) -> None:
        plan = container.workout_repo.latest_plan(user.user_id)
        if not plan:
            status_text.value = "No workout plan to export yet. Generate one first."
            status_text.color = theme.ACCENT_WARNING
            page.update()
            return
        path = container.pdf_service.export_workout_plan(user.user_id, user, plan)
        status_text.value = f"Exported: {path.name}"
        status_text.color = theme.ACCENT_SECONDARY
        refresh_list()

    def export_nutrition(e=None) -> None:
        plan = container.nutrition_repo.latest_plan(user.user_id)
        if not plan:
            status_text.value = "No nutrition plan to export yet. Generate one first."
            status_text.color = theme.ACCENT_WARNING
            page.update()
            return
        path = container.pdf_service.export_nutrition_plan(user.user_id, user, plan)
        status_text.value = f"Exported: {path.name}"
        status_text.color = theme.ACCENT_SECONDARY
        refresh_list()

    def export_progress(e=None) -> None:
        entries = container.goal_service.list_progress(user.user_id)
        if not entries:
            status_text.value = "No progress entries to export yet."
            status_text.color = theme.ACCENT_WARNING
            page.update()
            return
        path = container.pdf_service.export_progress_report(user.user_id, user, entries)
        status_text.value = f"Exported: {path.name}"
        status_text.color = theme.ACCENT_SECONDARY
        refresh_list()

    actions_card = theme.glass_card(
        ft.Column(
            [
                theme.section_title("Generate a Report"),
                ft.Row(
                    [
                        theme.primary_button("Workout Plan PDF", export_workout, icon=ft.Icons.FITNESS_CENTER),
                        theme.primary_button("Nutrition Plan PDF", export_nutrition, icon=ft.Icons.RESTAURANT),
                        theme.primary_button("Progress Report PDF", export_progress, icon=ft.Icons.TRENDING_UP),
                    ],
                    spacing=12, wrap=True,
                ),
                status_text,
            ],
            spacing=14,
        ),
        padding=24,
    )

    history_card = theme.glass_card(
        ft.Column([theme.section_title("Previously Generated Reports"), ft.Container(height=8),
                    reports_list_container], spacing=10),
        padding=24,
    )

    return ft.Column(
        [
            theme.page_title("Reports Center"),
            ft.Text("All reports are generated in English.", color=theme.TEXT_SECONDARY, size=13),
            ft.Container(height=16),
            actions_card,
            ft.Container(height=20),
            history_card,
        ],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
