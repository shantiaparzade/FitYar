
from __future__ import annotations

import flet as ft

from domain.entities import ChatRole
from application.container import AppContainer
from infrastructure.ai.groq_client import AIServiceError
from presentation import theme
from presentation.session_state import SessionState


def build_coach_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user

    messages_column = ft.Column(spacing=14, scroll=ft.ScrollMode.AUTO, expand=True)
    input_field = ft.TextField(
        hint_text="Ask about technique, recovery, motivation... (پیام خود را بنویسید)",
        border_color=theme.BORDER_SUBTLE, focused_border_color=theme.ACCENT_PRIMARY,
        bgcolor=theme.SURFACE, color=theme.TEXT_PRIMARY, border_radius=10,
        expand=True, multiline=True, min_lines=1, max_lines=4,
    )
    sending = ft.ProgressRing(width=18, height=18, visible=False, color=theme.ACCENT_PRIMARY)
    status_text = ft.Text("", size=12, color=theme.ACCENT_ERROR)

    def bubble(role: ChatRole, content: str) -> ft.Container:
        is_user = role == ChatRole.USER
        return ft.Row(
            [
                ft.Container(
                    content=ft.Text(content, color=theme.TEXT_PRIMARY if not is_user else "#ffffff",
                                      size=14, selectable=True),
                    bgcolor=theme.ACCENT_PRIMARY if is_user else theme.SURFACE_GLASS,
                    padding=14, border_radius=14,
                    border=None if is_user else ft.border.all(1, theme.BORDER_SUBTLE),
                    width=520,
                )
            ],
            alignment=ft.MainAxisAlignment.END if is_user else ft.MainAxisAlignment.START,
        )

    def load_history() -> None:
        messages_column.controls.clear()
        history = container.chat_service.get_history(user.user_id)
        if not history:
            messages_column.controls.append(
                ft.Text("Ask me anything about calisthenics technique, recovery, or training plans. "
                         "می‌توانید به فارسی هم بنویسید.",
                         color=theme.TEXT_SECONDARY, size=13, italic=True))
        for msg in history[-50:]:
            if msg.role != ChatRole.SYSTEM:
                messages_column.controls.append(bubble(msg.role, msg.content))

    def send_message(e=None) -> None:
        text = (input_field.value or "").strip()
        if not text:
            return
        input_field.value = ""
        status_text.value = ""
        messages_column.controls.append(bubble(ChatRole.USER, text))
        sending.visible = True
        page.update()

        try:
            reply = container.chat_service.send_message(user, text)
            messages_column.controls.append(bubble(ChatRole.ASSISTANT, reply.content))
        except AIServiceError as exc:
            status_text.value = str(exc)
        finally:
            sending.visible = False
            page.update()

    input_field.on_submit = send_message
    load_history()

    chat_card = theme.glass_card(
        ft.Column(
            [
                ft.Container(content=messages_column, expand=True),
                ft.Divider(color=theme.BORDER_SUBTLE),
                ft.Row(
                    [input_field, sending,
                     ft.IconButton(icon=ft.Icons.SEND, icon_color=theme.ACCENT_PRIMARY,
                                    on_click=send_message)],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                status_text,
            ],
            expand=True,
        ),
        padding=24,
    )
    chat_card.expand = True

    return ft.Column(
        [
            theme.page_title("AI Coach"),
            ft.Text("Calisthenics technique, recovery, and motivation. Not a substitute for "
                     "medical or professional advice.", color=theme.TEXT_SECONDARY, size=13),
            ft.Container(height=12),
            chat_card,
        ],
        expand=True,
    )
