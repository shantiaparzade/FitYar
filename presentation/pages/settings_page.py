
from __future__ import annotations

import flet as ft

from infrastructure.security.api_key_config import AppConfig
from application.container import AppContainer
from presentation import theme
from presentation.session_state import SessionState


def build_settings_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:

    api_key_field = theme.labeled_field(
        "Groq API key", value=container.config.groq_api_key, width=480,
        password=True, can_reveal_password=True,
    )
    text_model_field = theme.labeled_field(
        "Groq text model", value=container.config.groq_text_model, width=480)
    vision_model_field = theme.labeled_field(
        "Groq vision model", value=container.config.groq_vision_model, width=480)

    status_text = ft.Text("", size=13)
    connection_status = ft.Text(
        "Configured" if container.groq_client.is_configured() else "Not configured",
        color=theme.ACCENT_SECONDARY if container.groq_client.is_configured() else theme.ACCENT_ERROR,
        size=13, weight=ft.FontWeight.W_600,
    )

    def save_settings(e=None) -> None:
        new_config = AppConfig(
            groq_api_key=(api_key_field.value or "").strip(),
            language=container.config.language,
            groq_text_model=(text_model_field.value or "").strip() or container.config.groq_text_model,
            groq_vision_model=(vision_model_field.value or "").strip() or container.config.groq_vision_model,
        )
        container.save_config(new_config)
        status_text.value = "Settings saved."
        status_text.color = theme.ACCENT_SECONDARY
        connection_status.value = "Configured" if container.groq_client.is_configured() else "Not configured"
        connection_status.color = (theme.ACCENT_SECONDARY if container.groq_client.is_configured()
                                     else theme.ACCENT_ERROR)
        page.update()

    def test_connection(e=None) -> None:
        if not container.groq_client.is_configured():
            status_text.value = "Add and save an API key first."
            status_text.color = theme.ACCENT_WARNING
            page.update()
            return
        models = container.groq_client.list_available_models()
        if models:
            status_text.value = f"Connected. {len(models)} models available."
            status_text.color = theme.ACCENT_SECONDARY
        else:
            status_text.value = "Could not connect. Check your API key."
            status_text.color = theme.ACCENT_ERROR
        page.update()

    api_card = theme.glass_card(
        ft.Column(
            [
                ft.Row([theme.section_title("Groq API Configuration"), connection_status],
                        spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Text(
                    "Paste your Groq API key below. You can get one from console.groq.com. "
                    "This is also editable directly in config.json at the project root.",
                    color=theme.TEXT_SECONDARY, size=12,
                ),
                ft.Container(height=8),
                api_key_field,
                text_model_field,
                vision_model_field,
                ft.Container(height=12),
                ft.Row(
                    [theme.primary_button("Save", save_settings, icon=ft.Icons.SAVE),
                     theme.secondary_button("Test connection", test_connection, icon=ft.Icons.WIFI_TETHERING),
                     status_text],
                    spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
            ],
            spacing=12,
        ),
        padding=28,
    )

    about_card = theme.glass_card(
        ft.Column(
            [
                theme.section_title("About FitYar"),
                ft.Text("AI-Powered Calisthenics Personal Trainer", color=theme.TEXT_SECONDARY, size=13),
                ft.Text("All data is stored locally as JSON files under /data. "
                         "No data is sent anywhere except to Groq for AI features.",
                         color=theme.TEXT_SECONDARY, size=12),
            ],
            spacing=6,
        ),
        padding=24,
    )

    return ft.Column(
        [
            theme.page_title("Settings"),
            ft.Container(height=16),
            api_card,
            ft.Container(height=20),
            about_card,
        ],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
