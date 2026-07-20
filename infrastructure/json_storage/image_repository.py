
from __future__ import annotations

import base64
import logging
import uuid
from io import BytesIO
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from domain.entities import ImageCategory, BodyImageRecord
from infrastructure.json_storage import paths

logger = logging.getLogger("fityar.repo.image")

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
MAX_DIMENSION = 1600          # px, longest side after resize
STORAGE_JPEG_QUALITY = 85
MAX_UPLOAD_SIZE_BYTES = 25 * 1024 * 1024  # 25MB raw upload ceiling
GROQ_MAX_IMAGE_BYTES = 20 * 1024 * 1024   # Groq's documented per-image limit


class InvalidImageError(Exception):
    pass


class ImageRepository:

    def validate_and_store(self, user_id: str, category: ImageCategory,
                            raw_bytes: bytes) -> BodyImageRecord:
        if len(raw_bytes) > MAX_UPLOAD_SIZE_BYTES:
            raise InvalidImageError("Image file is too large (max 25MB).")

        try:
            img = Image.open(BytesIO(raw_bytes))
            img.verify()  # raises if the file isn't a genuine image
            # verify() invalidates the file pointer; reopen to actually use it
            img = Image.open(BytesIO(raw_bytes))
            img.load()
        except (UnidentifiedImageError, OSError) as exc:
            raise InvalidImageError("File is not a valid image.") from exc

        if img.format not in ALLOWED_FORMATS:
            raise InvalidImageError(
                f"Unsupported image format: {img.format}. Use JPEG, PNG, or WEBP.")

        img = self._normalize(img)
        filename = f"{uuid.uuid4().hex[:10]}.jpg"
        dest_dir = paths.images_dir(user_id, category.value)
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / filename

        img.save(dest_path, format="JPEG", quality=STORAGE_JPEG_QUALITY, optimize=True)
        stored_size = dest_path.stat().st_size

        logger.info("Stored image %s for user %s (category=%s, %d -> %d bytes)",
                    filename, user_id, category.value, len(raw_bytes), stored_size)

        from datetime import datetime
        return BodyImageRecord(
            filename=filename,
            category=category,
            uploaded_at=datetime.now().isoformat(timespec="seconds"),
            original_size_bytes=len(raw_bytes),
            stored_size_bytes=stored_size,
        )

    @staticmethod
    def _normalize(img: Image.Image) -> Image.Image:
        img = img.convert("RGB")
        if max(img.size) > MAX_DIMENSION:
            ratio = MAX_DIMENSION / max(img.size)
            new_size = (int(img.size[0] * ratio), int(img.size[1] * ratio))
            img = img.resize(new_size, Image.LANCZOS)
        return img

    def list_images(self, user_id: str, category: ImageCategory) -> list[Path]:
        directory = paths.images_dir(user_id, category.value)
        if not directory.exists():
            return []
        return sorted(directory.glob("*.jpg"))

    def encode_for_ai(self, image_path: Path) -> str:
        raw = image_path.read_bytes()
        if len(raw) > GROQ_MAX_IMAGE_BYTES:
            img = Image.open(image_path).convert("RGB")
            buf = BytesIO()
            quality = 70
            img.save(buf, format="JPEG", quality=quality, optimize=True)
            raw = buf.getvalue()
        encoded = base64.b64encode(raw).decode("utf-8")
        return f"data:image/jpeg;base64,{encoded}"

    def delete_image(self, user_id: str, category: ImageCategory, filename: str) -> None:
        path = paths.images_dir(user_id, category.value) / filename
        if path.exists():
            path.unlink()
            logger.info("Deleted image %s for user %s", filename, user_id)
