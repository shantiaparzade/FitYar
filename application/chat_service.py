
from __future__ import annotations

import logging

from domain.entities import ChatMessage, ChatRole, UserProfile
from infrastructure.ai.groq_client import GroqClient, AIServiceError, AIErrorReason, ChatTurn
from infrastructure.ai.prompts import build_coach_messages
from infrastructure.json_storage.chat_repository import ChatRepository

logger = logging.getLogger("fityar.app.chat")

HISTORY_WINDOW = 12  # number of recent messages fed back as context


class ChatCoachService:

    def __init__(self, groq_client: GroqClient, chat_repo: ChatRepository):
        self._groq = groq_client
        self._repo = chat_repo

    def get_history(self, user_id: str) -> list[ChatMessage]:
        return self._repo.list_messages(user_id)

    def send_message(self, profile: UserProfile, user_text: str) -> ChatMessage:
        user_message = ChatMessage.new(ChatRole.USER, user_text)
        self._repo.append_message(profile.user_id, user_message)

        recent = self._repo.list_messages(profile.user_id, limit=HISTORY_WINDOW)
        history_dicts = [
            {"role": m.role.value, "content": m.content}
            for m in recent
            if m.message_id != user_message.message_id
        ]

        if not self._groq.is_configured():
            raise AIServiceError(
                AIErrorReason.AUTH_FAILED,
                "No Groq API key configured. Add your key in Settings to chat with the AI coach.",
            )

        prompt_messages = build_coach_messages(profile, history_dicts, user_text)
        turns = [ChatTurn(role=m["role"], content=m["content"]) for m in prompt_messages]

        reply_text = self._groq.chat(turns, temperature=0.7, max_tokens=700)

        assistant_message = ChatMessage.new(ChatRole.ASSISTANT, reply_text)
        self._repo.append_message(profile.user_id, assistant_message)
        return assistant_message
