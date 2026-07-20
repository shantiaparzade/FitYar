
from __future__ import annotations

import logging

from domain.entities import ImageCategory, BodyImageRecord
from infrastructure.ai.groq_client import GroqClient, AIServiceError, AIErrorReason
from infrastructure.ai.prompts import IMAGE_ANALYSIS_PROMPT
from infrastructure.json_storage.image_repository import ImageRepository, InvalidImageError

logger = logging.getLogger("fityar.app.image")


class ImageAnalysisService:

    def __init__(self, groq_client: GroqClient, image_repo: ImageRepository):
        self._groq = groq_client
        self._images = image_repo

    def upload_image(self, user_id: str, category: ImageCategory,
                      raw_bytes: bytes) -> BodyImageRecord:
        return self._images.validate_and_store(user_id, category, raw_bytes)

    def analyze_latest(self, user_id: str, max_images: int = 3) -> str:
        if not self._groq.is_configured():
            raise AIServiceError(
                AIErrorReason.AUTH_FAILED,
                "No Groq API key configured. Add your key in Settings to use image analysis.",
            )

        images = self._images.list_images(user_id, ImageCategory.PROGRESS)
        if not images:
            images = self._images.list_images(user_id, ImageCategory.BEFORE)
        if not images:
            raise ValueError("No images available to analyze. Upload a photo first.")

        recent = images[-max_images:]
        data_uris = [self._images.encode_for_ai(p) for p in recent]
        return self._groq.analyze_image(IMAGE_ANALYSIS_PROMPT, data_uris)
