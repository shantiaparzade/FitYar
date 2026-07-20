
from __future__ import annotations

import flet as ft

from application.container import AppContainer
from infrastructure.ai.groq_client import AIServiceError
from presentation import theme
from presentation.session_state import SessionState


def build_nutrition_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user

    result_column = ft.Column(spacing=12)
    status_text = ft.Text("", size=13)
    loading = ft.ProgressRing(width=20, height=20, visible=False, color=theme.ACCENT_PRIMARY)

    def macro_chip(label: str, value: str, accent: str) -> ft.Container:
        return ft.Container(
            content=ft.Column(
                [ft.Text(value, size=18, weight=ft.FontWeight.BOLD, color=accent),
                 ft.Text(label, size=12, color=theme.TEXT_SECONDARY)],
                spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=16, border_radius=12, bgcolor=theme.SURFACE,
            border=ft.border.all(1, theme.BORDER_SUBTLE), width=140,
        )

    def render_plan(plan, used_ai: bool) -> None:
        result_column.controls.clear()

        if not used_ai:
            result_column.controls.append(
                ft.Container(
                    content=ft.Row(
                        [ft.Icon(ft.Icons.INFO_OUTLINE, color=theme.ACCENT_WARNING, size=18),
                         ft.Text("AI was unavailable, so these targets were calculated using "
                                  "the Mifflin-St Jeor formula instead.",
                                  color=theme.TEXT_SECONDARY, size=12)],
                        spacing=8,
                    ),
                    bgcolor="#2a2410", padding=12, border_radius=8,
                )
            )

        result_column.controls.append(
            ft.Row(
                [
                    macro_chip("Calories/day", f"{plan.daily_calories}", theme.ACCENT_PRIMARY),
                    macro_chip("Protein", f"{plan.protein_g}g", theme.ACCENT_SECONDARY),
                    macro_chip("Carbs", f"{plan.carbs_g}g", theme.ACCENT_WARNING),
                    macro_chip("Fat", f"{plan.fat_g}g", theme.TEXT_PRIMARY),
                    macro_chip("Water", f"{plan.water_intake_liters}L", theme.ACCENT_SECONDARY),
                ],
                spacing=12, wrap=True,
            )
        )

        if plan.meal_suggestions:
            result_column.controls.append(ft.Container(height=8))
            result_column.controls.append(theme.section_title("Meal Suggestions"))
            for s in plan.meal_suggestions:
                result_column.controls.append(
                    ft.Row([ft.Icon(ft.Icons.CIRCLE, size=6, color=theme.ACCENT_PRIMARY),
                             ft.Text(s, color=theme.TEXT_SECONDARY, size=13, expand=True)], spacing=8))

        result_column.controls.append(ft.Container(height=8))
        result_column.controls.append(ft.Text(plan.disclaimer, size=11, color=theme.TEXT_SECONDARY,
                                                 italic=True))

        export_button = theme.secondary_button(
            "Export as PDF", lambda e: export_pdf(plan), icon=ft.Icons.PICTURE_AS_PDF_OUTLINED)
        result_column.controls.append(ft.Container(height=12))
        result_column.controls.append(export_button)
        page.update()

    def export_pdf(plan) -> None:
        path = container.pdf_service.export_nutrition_plan(user.user_id, user, plan)
        status_text.value = f"Saved to {path}"
        status_text.color = theme.ACCENT_SECONDARY
        page.update()

    def generate(e=None) -> None:
        status_text.value = ""
        loading.visible = True
        page.update()
        try:
            plan, used_ai = container.nutrition_service.generate_plan(user)
            render_plan(plan, used_ai)
        except AIServiceError as exc:
            status_text.value = str(exc)
            status_text.color = theme.ACCENT_ERROR
        finally:
            loading.visible = False
            page.update()

    existing = container.nutrition_repo.latest_plan(user.user_id)
    if existing:
        render_plan(existing, used_ai=True)

    if not user.height_cm or not user.weight_kg:
        result_column.controls.append(
            ft.Text("Add your height and weight in Profile for more accurate targets.",
                     color=theme.ACCENT_WARNING, size=13))

    results_card = theme.glass_card(result_column, padding=28)

    return ft.Column(
        [
            theme.page_title("Nutrition Planner"),
            ft.Text("General nutrition guidance based on your profile. Not medical advice.",
                     color=theme.TEXT_SECONDARY, size=14),
            ft.Container(height=16),
            ft.Row([theme.primary_button("Generate plan", generate, icon=ft.Icons.AUTO_AWESOME), loading],
                    spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            status_text,
            ft.Container(height=16),
            results_card,
        ],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
