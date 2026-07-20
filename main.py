from __future__ import annotations

import flet as ft

from infrastructure.logging_config import configure_logging
from infrastructure.security.api_key_config import ensure_config_exists
from application.container import build_container
from presentation.router import AppRouter


def main(page: ft.Page) -> None:
    page.title = "FitYar - AI Calisthenics Trainer"
    container = build_container()
    router = AppRouter(page, container)
    router.start()


if __name__ == "__main__":
    configure_logging()
    ensure_config_exists()
    ft.app(target=main)