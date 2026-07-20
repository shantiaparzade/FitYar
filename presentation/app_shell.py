
from __future__ import annotations

import flet as ft

from presentation import theme


NAV_ITEMS = [
    ("dashboard", ft.Icons.DASHBOARD_OUTLINED, "Dashboard"),
    ("profile", ft.Icons.PERSON_OUTLINE, "Profile"),
    ("workout", ft.Icons.FITNESS_CENTER_OUTLINED, "Workout Generator"),
    ("nutrition", ft.Icons.RESTAURANT_OUTLINED, "Nutrition Planner"),
    ("coach", ft.Icons.CHAT_BUBBLE_OUTLINE, "AI Coach"),
    ("progress", ft.Icons.TRENDING_UP_OUTLINED, "Progress Tracking"),
    ("images", ft.Icons.PHOTO_LIBRARY_OUTLINED, "Image Comparison"),
    ("reports", ft.Icons.PICTURE_AS_PDF_OUTLINED, "Reports Center"),
    ("settings", ft.Icons.SETTINGS_OUTLINED, "Settings"),
]


def build_shell(page: ft.Page, active_key: str, content: ft.Control,
                  on_nav, on_logout, username: str) -> ft.View:

    nav_buttons = []
    for key, icon, label in NAV_ITEMS:
        is_active = key == active_key
        nav_buttons.append(
            ft.Container(
                content=ft.Row(
                    [ft.Icon(icon, size=20,
                              color=theme.ACCENT_PRIMARY if is_active else theme.TEXT_SECONDARY),
                     ft.Text(label, size=14,
                              color=theme.TEXT_PRIMARY if is_active else theme.TEXT_SECONDARY,
                              weight=ft.FontWeight.W_600 if is_active else ft.FontWeight.NORMAL)],
                    spacing=12,
                ),
                padding=ft.padding.symmetric(horizontal=16, vertical=12),
                border_radius=10,
                bgcolor=theme.SURFACE_GLASS if is_active else None,
                on_click=lambda e, k=key: on_nav(k),
                ink=True,
            )
        )

    sidebar = ft.Container(
        width=260,
        bgcolor=theme.SURFACE,
        padding=20,
        content=ft.Column(
            [
                ft.Row([ft.Icon(ft.Icons.FITNESS_CENTER, color=theme.ACCENT_PRIMARY, size=26),
                         ft.Text("FitYar", size=20, weight=ft.FontWeight.BOLD,
                                  font_family=theme.FONT_DISPLAY, color=theme.TEXT_PRIMARY)],
                        spacing=10),
                ft.Container(height=20),
                ft.Column(nav_buttons, spacing=4),
                ft.Container(expand=True),
                ft.Divider(color=theme.BORDER_SUBTLE),
                ft.Row(
                    [ft.Icon(ft.Icons.ACCOUNT_CIRCLE, color=theme.TEXT_SECONDARY),
                     ft.Text(username, color=theme.TEXT_SECONDARY, size=13, expand=True)],
                    spacing=8,
                ),
                ft.TextButton(
                    "Log out", icon=ft.Icons.LOGOUT, on_click=lambda e: on_logout(),
                    style=ft.ButtonStyle(color=theme.ACCENT_ERROR),
                ),
            ],
            expand=True,
        ),
    )

    content_area = ft.Container(
        content=content,
        expand=True,
        padding=32,
        bgcolor=theme.BG_DARK,
    )

    return ft.View(
        route=f"/{active_key}",
        bgcolor=theme.BG_DARK,
        padding=0,
        controls=[ft.Row([sidebar, content_area], expand=True, spacing=0)],
    )
