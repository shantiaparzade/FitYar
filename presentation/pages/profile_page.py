
from __future__ import annotations

import flet as ft

from domain.entities import ExperienceLevel, ActivityLevel, FitnessGoal, Sex
from application.container import AppContainer
from presentation import theme
from presentation.session_state import SessionState


def build_profile_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user

    full_name_field = theme.labeled_field("Full name", value=user.full_name, width=380)
    age_field = theme.labeled_field("Age", value=str(user.age) if user.age else "", width=180)
    height_field = theme.labeled_field("Height (cm)", value=str(user.height_cm) if user.height_cm else "", width=180)
    weight_field = theme.labeled_field("Weight (kg)", value=str(user.weight_kg) if user.weight_kg else "", width=180)
    days_field = theme.labeled_field("Training days/week",
                                       value=str(user.training_days_per_week), width=180)

    sex_dropdown = ft.Dropdown(
        label="Sex", value=user.sex.value, width=180,
        border_color=theme.BORDER_SUBTLE, color=theme.TEXT_PRIMARY,
        options=[ft.dropdown.Option(s.value, s.value.title()) for s in Sex],
    )
    experience_dropdown = ft.Dropdown(
        label="Experience level", value=user.experience_level.value, width=260,
        border_color=theme.BORDER_SUBTLE, color=theme.TEXT_PRIMARY,
        options=[ft.dropdown.Option(s.value, s.value.title()) for s in ExperienceLevel],
    )
    activity_dropdown = ft.Dropdown(
        label="Activity level", value=user.activity_level.value, width=260,
        border_color=theme.BORDER_SUBTLE, color=theme.TEXT_PRIMARY,
        options=[ft.dropdown.Option(s.value, s.value.replace("_", " ").title()) for s in ActivityLevel],
    )
    goal_dropdown = ft.Dropdown(
        label="Primary goal", value=user.primary_goal.value, width=260,
        border_color=theme.BORDER_SUBTLE, color=theme.TEXT_PRIMARY,
        options=[ft.dropdown.Option(g.value, g.value.replace("_", " ").title()) for g in FitnessGoal],
    )

    status_text = ft.Text("", size=13)

    def save(e=None) -> None:
        try:
            user.full_name = full_name_field.value.strip()
            user.age = int(age_field.value) if age_field.value else None
            user.height_cm = float(height_field.value) if height_field.value else None
            user.weight_kg = float(weight_field.value) if weight_field.value else None
            user.training_days_per_week = int(days_field.value) if days_field.value else 3
            user.sex = Sex(sex_dropdown.value)
            user.experience_level = ExperienceLevel(experience_dropdown.value)
            user.activity_level = ActivityLevel(activity_dropdown.value)
            user.primary_goal = FitnessGoal(goal_dropdown.value)
        except ValueError:
            status_text.value = "Please check that age/height/weight/days are valid numbers."
            status_text.color = theme.ACCENT_ERROR
            page.update()
            return

        from datetime import datetime
        user.updated_at = datetime.now().isoformat(timespec="seconds")
        container.user_repo.save_profile(user)
        status_text.value = "Profile saved."
        status_text.color = theme.ACCENT_SECONDARY
        page.update()

    bmi = user.bmi()
    bmi_text = ft.Text(f"BMI: {bmi}" if bmi else "BMI: add height & weight to calculate",
                         color=theme.TEXT_SECONDARY, size=13)

    form_card = theme.glass_card(
        ft.Column(
            [
                theme.section_title("Personal Information"),
                ft.Container(height=8),
                full_name_field,
                ft.Row([age_field, sex_dropdown], spacing=16),
                ft.Row([height_field, weight_field], spacing=16),
                bmi_text,
                ft.Container(height=12),
                theme.section_title("Training Profile"),
                ft.Container(height=8),
                ft.Row([experience_dropdown, activity_dropdown], spacing=16),
                ft.Row([goal_dropdown, days_field], spacing=16),
                ft.Container(height=16),
                ft.Row([theme.primary_button("Save changes", save, icon=ft.Icons.SAVE), status_text],
                        spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ],
            spacing=14,
        ),
        padding=32,
    )

    return ft.Column(
        [theme.page_title("Profile"), ft.Container(height=16), form_card],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
