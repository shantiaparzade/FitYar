
from __future__ import annotations

import logging
from dataclasses import asdict

from domain.entities import ChatMessage, ChatRole
from infrastructure.json_storage import paths
from infrastructure.json_storage.json_file_io import atomic_write_json, read_json_with_recovery

logger = logging.getLogger("fityar.repo.chat")

MAX_STORED_MESSAGES = 500


class ChatRepository:

    def _load_raw(self, user_id: str) -> list[dict]:
        return read_json_with_recovery(paths.chat_history_path(user_id), default=[])

    def list_messages(self, user_id: str, limit: int | None = None) -> list[ChatMessage]:
        raw_list = self._load_raw(user_id)
        messages = []
        for raw in raw_list:
            try:
                messages.append(ChatMessage(
                    message_id=raw["message_id"],
                    role=ChatRole(raw["role"]),
                    content=raw["content"],
                    timestamp=raw.get("timestamp", ""),
                ))
            except (KeyError, ValueError) as exc:
                logger.warning("Skipping malformed chat message for %s: %s", user_id, exc)
        if limit:
            return messages[-limit:]
        return messages

    def append_message(self, user_id: str, message: ChatMessage) -> None:
        raw_list = self._load_raw(user_id)
        d = asdict(message)
        d["role"] = message.role.value
        raw_list.append(d)

        if len(raw_list) > MAX_STORED_MESSAGES:
            raw_list = raw_list[-MAX_STORED_MESSAGES:]
            logger.info("Pruned chat history for user %s to %d messages",
                        user_id, MAX_STORED_MESSAGES)

        atomic_write_json(paths.chat_history_path(user_id), raw_list)
