
from __future__ import annotations

import flet as ft

from application.container import AppContainer
from presentation import theme
from presentation.app_shell import build_shell
from presentation.session_state import SessionState

from presentation.pages.auth_page import build_auth_view
from presentation.pages.dashboard_page import build_dashboard_view
from presentation.pages.profile_page import build_profile_view
from presentation.pages.workout_page import build_workout_view
from presentation.pages.nutrition_page import build_nutrition_view
from presentation.pages.coach_page import build_coach_view
from presentation.pages.progress_page import build_progress_view
from presentation.pages.images_page import build_images_view
from presentation.pages.reports_page import build_reports_view
from presentation.pages.settings_page import build_settings_view


PAGE_BUILDERS = {
    "dashboard": build_dashboard_view,
    "profile": build_profile_view,
    "workout": build_workout_view,
    "nutrition": build_nutrition_view,
    "coach": build_coach_view,
    "progress": build_progress_view,
    "images": build_images_view,
    "reports": build_reports_view,
    "settings": build_settings_view,
}


class AppRouter:

    def __init__(self, page: ft.Page, container: AppContainer):
        self.page = page
        self.container = container
        self.session = SessionState()
        self.current_key = "dashboard"

    def start(self) -> None:
        theme.apply_theme(self.page)
        self.show_auth()

    def show_auth(self) -> None:
        self.page.views.clear()
        view = build_auth_view(self.page, self.container, self.session, self.on_authenticated)
        self.page.views.append(view)
        self.page.update()

    def on_authenticated(self) -> None:
        self.current_key = "dashboard"
        self.show_shell()

    def navigate(self, key: str) -> None:
        if key not in PAGE_BUILDERS:
            return
        self.current_key = key
        self.show_shell()

    def logout(self) -> None:
        self.session.logout()
        self.show_auth()

    def show_shell(self) -> None:
        if not self.session.is_logged_in():
            self.show_auth()
            return

        builder = PAGE_BUILDERS[self.current_key]
        content = builder(self.page, self.container, self.session)

        view = build_shell(
            self.page,
            active_key=self.current_key,
            content=content,
            on_nav=self.navigate,
            on_logout=self.logout,
            username=self.session.current_user.username,
        )
        self.page.views.clear()
        self.page.views.append(view)
        self.page.update()
