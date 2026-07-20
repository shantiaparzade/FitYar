
from __future__ import annotations

import flet as ft

from domain.entities import ImageCategory
from application.container import AppContainer
from infrastructure.ai.groq_client import AIServiceError
from infrastructure.json_storage.image_repository import InvalidImageError
from presentation import theme
from presentation.session_state import SessionState


def build_images_view(page: ft.Page, container: AppContainer, session: SessionState) -> ft.Control:
    user = session.current_user

    upload_status = ft.Text("", size=12)
    analysis_text = ft.Text("", size=13, color=theme.TEXT_SECONDARY, selectable=True)
    analysis_loading = ft.ProgressRing(width=18, height=18, visible=False, color=theme.ACCENT_PRIMARY)

    category_columns: dict[ImageCategory, ft.Row] = {
        cat: ft.Row(spacing=10, wrap=True) for cat in ImageCategory
    }

    def render_thumbnails() -> None:
        for cat in ImageCategory:
            row = category_columns[cat]
            row.controls.clear()
            paths = container.image_repo.list_images(user.user_id, cat)
            for p in paths[-6:]:  # show most recent 6 per category
                row.controls.append(
                    ft.Container(
                        content=ft.Image(src=str(p), width=110, height=110, fit=ft.ImageFit.COVER,
                                           border_radius=10),
                        border_radius=10, border=ft.border.all(1, theme.BORDER_SUBTLE),
                    )
                )
            if not paths:
                row.controls.append(ft.Text("No images yet.", color=theme.TEXT_SECONDARY, size=12))
        page.update()

    def make_upload_handler(category: ImageCategory):
        file_picker = ft.FilePicker()

        def on_result(e: ft.FilePickerResultEvent) -> None:
            if not e.files:
                return
            for f in e.files:
                try:
                    with open(f.path, "rb") as fh:
                        raw_bytes = fh.read()
                    container.image_repo.validate_and_store(user.user_id, category, raw_bytes)
                except InvalidImageError as exc:
                    upload_status.value = str(exc)
                    upload_status.color = theme.ACCENT_ERROR
                    page.update()
                    return
            upload_status.value = f"Uploaded to {category.value}."
            upload_status.color = theme.ACCENT_SECONDARY
            render_thumbnails()

        file_picker.on_result = on_result
        page.overlay.append(file_picker)
        return file_picker, lambda e: file_picker.pick_files(
            allow_multiple=True, allowed_extensions=["jpg", "jpeg", "png", "webp"])

    def category_section(category: ImageCategory) -> ft.Column:
        picker, open_picker = make_upload_handler(category)
        return ft.Column(
            [
                ft.Row(
                    [theme.section_title(category.value.title()),
                     theme.secondary_button("Upload", open_picker, icon=ft.Icons.UPLOAD)],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                category_columns[category],
            ],
            spacing=10,
        )

    def run_analysis(e=None) -> None:
        analysis_text.value = ""
        analysis_loading.visible = True
        page.update()
        try:
            result = container.image_service.analyze_latest(user.user_id)
            analysis_text.value = result
            analysis_text.color = theme.TEXT_PRIMARY
        except AIServiceError as exc:
            analysis_text.value = str(exc)
            analysis_text.color = theme.ACCENT_ERROR
        except ValueError as exc:
            analysis_text.value = str(exc)
            analysis_text.color = theme.ACCENT_WARNING
        finally:
            analysis_loading.visible = False
            page.update()

    render_thumbnails()

    upload_card = theme.glass_card(
        ft.Column(
            [category_section(cat) for cat in ImageCategory] + [upload_status],
            spacing=20,
        ),
        padding=24,
    )

    analysis_card = theme.glass_card(
        ft.Column(
            [
                ft.Row(
                    [theme.section_title("AI Body Analysis"),
                     theme.primary_button("Analyze recent photos", run_analysis, icon=ft.Icons.AUTO_AWESOME),
                     analysis_loading],
                    spacing=16, vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text("Qualitative, general observations only - not a medical or precise "
                         "body-composition measurement.", size=11, color=theme.TEXT_SECONDARY, italic=True),
                ft.Container(height=8),
                analysis_text,
            ],
            spacing=10,
        ),
        padding=24,
    )

    return ft.Column(
        [
            theme.page_title("Image Comparison"),
            ft.Container(height=16),
            upload_card,
            ft.Container(height=20),
            analysis_card,
        ],
        scroll=ft.ScrollMode.AUTO, expand=True,
    )
