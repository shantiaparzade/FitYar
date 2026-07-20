
from __future__ import annotations

import flet as ft

from application.container import AppContainer
from infrastructure.json_storage.user_repository import UsernameTakenError
from presentation import theme
from presentation.session_state import SessionState


def build_auth_view(page: ft.Page, container: AppContainer, session: SessionState,
                      on_authenticated) -> ft.View:

    mode = {"value": "login"}  # mutable holder so inner closures can flip it

    username_field = theme.labeled_field("Username", width=320)
    password_field = theme.labeled_field("Password", password=True, can_reveal_password=True, width=320)
    full_name_field = theme.labeled_field("Full name (optional)", width=320, visible=False)
    error_text = ft.Text("", color=theme.ACCENT_ERROR, size=13)

    title_text = ft.Text("Welcome back", size=24, weight=ft.FontWeight.BOLD,
                           font_family=theme.FONT_DISPLAY, color=theme.TEXT_PRIMARY)
    subtitle_text = ft.Text("Log in to continue your training.", size=14, color=theme.TEXT_SECONDARY)

    def show_error(message: str) -> None:
        error_text.value = message
        page.update()

    def do_login(e=None) -> None:
        error_text.value = ""
        if not username_field.value or not password_field.value:
            show_error("Enter both username and password.")
            return
        profile = container.user_repo.authenticate(username_field.value.strip(), password_field.value)
        if profile is None:
            show_error("Incorrect username or password.")
            return
        session.current_user = profile
        on_authenticated()

    def do_register(e=None) -> None:
        error_text.value = ""
        if not username_field.value or not password_field.value:
            show_error("Choose a username and password.")
            return
        if len(password_field.value) < 6:
            show_error("Password must be at least 6 characters.")
            return
        try:
            profile = container.user_repo.register(
                username_field.value.strip(),
                password_field.value,
                full_name_field.value.strip() if full_name_field.value else "",
            )
        except UsernameTakenError:
            show_error("That username is already taken.")
            return
        session.current_user = profile
        on_authenticated()

    def toggle_mode(e=None) -> None:
        error_text.value = ""
        if mode["value"] == "login":
            mode["value"] = "register"
            title_text.value = "Create your account"
            subtitle_text.value = "Set up your FitYar profile to get started."
            full_name_field.visible = True
            submit_button.text = "Create account"
            submit_button.on_click = do_register
            toggle_link.text = "Already have an account? Log in"
        else:
            mode["value"] = "login"
            title_text.value = "Welcome back"
            subtitle_text.value = "Log in to continue your training."
            full_name_field.visible = False
            submit_button.text = "Log in"
            submit_button.on_click = do_login
            toggle_link.text = "New here? Create an account"
        page.update()

    submit_button = theme.primary_button("Log in", do_login, width=320)
    toggle_link = ft.TextButton(
        "New here? Create an account",
        on_click=toggle_mode,
        style=ft.ButtonStyle(color=theme.ACCENT_PRIMARY),
    )

    form_card = theme.glass_card(
        ft.Column(
            [
                ft.Container(
                    content=ft.Icon(ft.Icons.FITNESS_CENTER, size=40, color=theme.ACCENT_PRIMARY),
                    alignment=ft.alignment.center,
                ),
                ft.Container(height=8),
                title_text,
                subtitle_text,
                ft.Container(height=16),
                username_field,
                password_field,
                full_name_field,
                error_text,
                ft.Container(height=8),
                submit_button,
                toggle_link,
            ],
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=36,
    )

    return ft.View(
        route="/auth",
        bgcolor=theme.BG_DARK,
        controls=[
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("FitYar", size=42, weight=ft.FontWeight.BOLD,
                                 font_family=theme.FONT_DISPLAY, color=theme.TEXT_PRIMARY),
                        ft.Text("Your AI calisthenics coach.", size=15, color=theme.TEXT_SECONDARY),
                        ft.Container(height=24),
                        form_card,
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                alignment=ft.alignment.center,
                expand=True,
            )
        ],
    )
