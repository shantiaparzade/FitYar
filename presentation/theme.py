
from __future__ import annotations

import flet as ft

# -- Palette ----------------------------------------------------------------

BG_DARK = "#0d0d18"
SURFACE = "#16162a"
SURFACE_GLASS = "#1e1e38"
ACCENT_PRIMARY = "#7c5cff"     # violet
ACCENT_SECONDARY = "#3ddc97"  # mint green, used for success/progress
ACCENT_WARNING = "#ffb454"
ACCENT_ERROR = "#ff6584"
TEXT_PRIMARY = "#f1f1f7"
TEXT_SECONDARY = "#9696b5"
BORDER_SUBTLE = "#2c2c4a"

# -- Typography ---------------------------------------------------------------

FONT_DISPLAY = "Poppins"
FONT_BODY = "Inter"

GOOGLE_FONTS = {
    "Poppins": "https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-Bold.ttf",
    "Inter": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz%2Cwght%5D.ttf",
}


def apply_theme(page: ft.Page) -> None:
    page.bgcolor = BG_DARK
    page.fonts = GOOGLE_FONTS
    page.theme = ft.Theme(
        font_family=FONT_BODY,
        color_scheme=ft.ColorScheme(
            primary=ACCENT_PRIMARY,
            secondary=ACCENT_SECONDARY,
            surface=SURFACE,
            background=BG_DARK,
        ),
    )
    page.theme_mode = ft.ThemeMode.DARK
    page.window.min_width = 1100
    page.window.min_height = 720
    page.window.width = 1280
    page.window.height = 800


def glass_card(content: ft.Control, padding: int = 24) -> ft.Container:
    return ft.Container(
        content=content,
        padding=padding,
        border_radius=16,
        bgcolor=SURFACE_GLASS,
        border=ft.border.all(1, BORDER_SUBTLE),
        shadow=ft.BoxShadow(blur_radius=24, color="#00000055", offset=ft.Offset(0, 8)),
    )


def section_title(text: str) -> ft.Text:
    return ft.Text(text, size=20, weight=ft.FontWeight.W_600,
                    font_family=FONT_DISPLAY, color=TEXT_PRIMARY)


def page_title(text: str) -> ft.Text:
    return ft.Text(text, size=28, weight=ft.FontWeight.BOLD,
                    font_family=FONT_DISPLAY, color=TEXT_PRIMARY)


def primary_button(text: str, on_click, icon: str | None = None, width: int | None = None) -> ft.ElevatedButton:
    return ft.ElevatedButton(
        text=text,
        icon=icon,
        on_click=on_click,
        width=width,
        style=ft.ButtonStyle(
            bgcolor=ACCENT_PRIMARY,
            color="#ffffff",
            shape=ft.RoundedRectangleBorder(radius=10),
            padding=ft.padding.symmetric(horizontal=20, vertical=14),
        ),
    )


def secondary_button(text: str, on_click, icon: str | None = None) -> ft.OutlinedButton:
    return ft.OutlinedButton(
        text=text,
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            color=TEXT_PRIMARY,
            side=ft.BorderSide(1, BORDER_SUBTLE),
            shape=ft.RoundedRectangleBorder(radius=10),
            padding=ft.padding.symmetric(horizontal=20, vertical=14),
        ),
    )


def labeled_field(label: str, **kwargs) -> ft.TextField:
    return ft.TextField(
        label=label,
        border_color=BORDER_SUBTLE,
        focused_border_color=ACCENT_PRIMARY,
        bgcolor=SURFACE,
        color=TEXT_PRIMARY,
        label_style=ft.TextStyle(color=TEXT_SECONDARY),
        border_radius=10,
        **kwargs,
    )
