
from __future__ import annotations

import logging
from dataclasses import dataclass

from infrastructure.security.api_key_config import load_config, save_config, AppConfig
from infrastructure.ai.groq_client import GroqClient
from infrastructure.json_storage.user_repository import UserRepository
from infrastructure.json_storage.workout_repository import WorkoutRepository
from infrastructure.json_storage.nutrition_repository import NutritionRepository
from infrastructure.json_storage.goal_repository import GoalRepository
from infrastructure.json_storage.progress_repository import ProgressRepository
from infrastructure.json_storage.chat_repository import ChatRepository
from infrastructure.json_storage.image_repository import ImageRepository
from infrastructure.pdf.pdf_report_service import PdfReportService

from application.workout_service import WorkoutGeneratorService
from application.nutrition_service import NutritionService
from application.chat_service import ChatCoachService
from application.goal_progress_service import GoalTrackingService
from application.image_analysis_service import ImageAnalysisService

logger = logging.getLogger("fityar.container")


@dataclass
class AppContainer:
    config: AppConfig
    groq_client: GroqClient

    user_repo: UserRepository
    workout_repo: WorkoutRepository
    nutrition_repo: NutritionRepository
    goal_repo: GoalRepository
    progress_repo: ProgressRepository
    chat_repo: ChatRepository
    image_repo: ImageRepository

    workout_service: WorkoutGeneratorService
    nutrition_service: NutritionService
    chat_service: ChatCoachService
    goal_service: GoalTrackingService
    image_service: ImageAnalysisService
    pdf_service: PdfReportService

    def reload_groq_client(self) -> None:
        self.config = load_config()
        new_client = GroqClient(
            api_key=self.config.groq_api_key,
            text_model=self.config.groq_text_model,
            vision_model=self.config.groq_vision_model,
        )
        self.groq_client = new_client
        # Services hold a reference to the client object; since Python
        # passes references, we mutate them in place via re-injection.
        self.workout_service._groq = new_client
        self.nutrition_service._groq = new_client
        self.chat_service._groq = new_client
        self.image_service._groq = new_client

    def save_config(self, config: AppConfig) -> None:
        save_config(config)
        self.reload_groq_client()


def build_container() -> AppContainer:
    config = load_config()
    groq_client = GroqClient(
        api_key=config.groq_api_key,
        text_model=config.groq_text_model,
        vision_model=config.groq_vision_model,
    )

    user_repo = UserRepository()
    workout_repo = WorkoutRepository()
    nutrition_repo = NutritionRepository()
    goal_repo = GoalRepository()
    progress_repo = ProgressRepository()
    chat_repo = ChatRepository()
    image_repo = ImageRepository()

    container = AppContainer(
        config=config,
        groq_client=groq_client,
        user_repo=user_repo,
        workout_repo=workout_repo,
        nutrition_repo=nutrition_repo,
        goal_repo=goal_repo,
        progress_repo=progress_repo,
        chat_repo=chat_repo,
        image_repo=image_repo,
        workout_service=WorkoutGeneratorService(groq_client, workout_repo),
        nutrition_service=NutritionService(groq_client, nutrition_repo),
        chat_service=ChatCoachService(groq_client, chat_repo),
        goal_service=GoalTrackingService(goal_repo, progress_repo),
        image_service=ImageAnalysisService(groq_client, image_repo),
        pdf_service=PdfReportService(),
    )
    logger.info("App container built. Groq configured: %s", groq_client.is_configured())
    return container
