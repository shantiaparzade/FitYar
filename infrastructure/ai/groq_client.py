
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from enum import Enum
from typing import Optional

from groq import Groq, APIConnectionError, APIStatusError, APITimeoutError, AuthenticationError, RateLimitError

logger = logging.getLogger("fityar.ai.groq")

REQUEST_TIMEOUT_SECONDS = 30
MAX_RETRIES = 1  # one automatic retry on transient failure, per Phase 2 design


class AIErrorReason(str, Enum):
    AUTH_FAILED = "auth_failed"
    RATE_LIMITED = "rate_limited"
    TIMEOUT = "timeout"
    NETWORK = "network"
    INVALID_RESPONSE = "invalid_response"
    UNKNOWN = "unknown"


class AIServiceError(Exception):
    def __init__(self, reason: AIErrorReason, message: str):
        self.reason = reason
        super().__init__(message)


@dataclass
class ChatTurn:
    role: str   # "system" | "user" | "assistant"
    content: str


class GroqClient:

    def __init__(self, api_key: str, text_model: str, vision_model: str):
        self._text_model = text_model
        self._vision_model = vision_model
        self._client: Optional[Groq] = None
        self._api_key = api_key
        if api_key and api_key != "PASTE_YOUR_GROQ_API_KEY_HERE":
            self._client = Groq(api_key=api_key, timeout=REQUEST_TIMEOUT_SECONDS)

    def is_configured(self) -> bool:
        return self._client is not None

    def _require_client(self) -> Groq:
        if self._client is None:
            raise AIServiceError(
                AIErrorReason.AUTH_FAILED,
                "No Groq API key configured. Add your key in Settings.",
            )
        return self._client

    def _call_with_retry(self, fn, *args, **kwargs):
        last_exc: Exception | None = None
        for attempt in range(MAX_RETRIES + 1):
            try:
                return fn(*args, **kwargs)
            except AuthenticationError as exc:
                raise AIServiceError(
                    AIErrorReason.AUTH_FAILED,
                    "Groq rejected the API key. Check Settings.",
                ) from exc
            except RateLimitError as exc:
                raise AIServiceError(
                    AIErrorReason.RATE_LIMITED,
                    "Groq rate limit reached. Please wait a moment and try again.",
                ) from exc
            except APITimeoutError as exc:
                last_exc = exc
                logger.warning("Groq request timed out (attempt %d)", attempt + 1)
            except APIConnectionError as exc:
                last_exc = exc
                logger.warning("Groq connection error (attempt %d): %s", attempt + 1, exc)
            except APIStatusError as exc:
                raise AIServiceError(
                    AIErrorReason.UNKNOWN,
                    f"Groq returned an error (status {exc.status_code}).",
                ) from exc

            if attempt < MAX_RETRIES:
                time.sleep(1.5)

        if isinstance(last_exc, APITimeoutError):
            raise AIServiceError(AIErrorReason.TIMEOUT,
                                  "Groq did not respond in time. Try again.") from last_exc
        raise AIServiceError(AIErrorReason.NETWORK,
                              "Could not reach Groq. Check your internet connection.") from last_exc


    def chat(self, messages: list[ChatTurn], temperature: float = 0.7,
              max_tokens: int = 1024) -> str:
        client = self._require_client()

        def _do():
            response = client.chat.completions.create(
                model=self._text_model,
                messages=[{"role": m.role, "content": m.content} for m in messages],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            if not response.choices:
                raise AIServiceError(AIErrorReason.INVALID_RESPONSE, "Empty response from Groq.")
            return response.choices[0].message.content or ""

        return self._call_with_retry(_do)


    def analyze_image(self, prompt: str, image_data_uris: list[str],
                       max_tokens: int = 800) -> str:
        client = self._require_client()
        if len(image_data_uris) > 5:
            image_data_uris = image_data_uris[:5]
            logger.warning("Truncated image list to 5 (Groq limit)")

        content = [{"type": "text", "text": prompt}]
        for uri in image_data_uris:
            content.append({"type": "image_url", "image_url": {"url": uri}})

        def _do():
            response = client.chat.completions.create(
                model=self._vision_model,
                messages=[{"role": "user", "content": content}],
                max_tokens=max_tokens,
            )
            if not response.choices:
                raise AIServiceError(AIErrorReason.INVALID_RESPONSE, "Empty response from Groq.")
            return response.choices[0].message.content or ""

        return self._call_with_retry(_do)

    def list_available_models(self) -> list[str]:
        client = self._require_client()

        def _do():
            models = client.models.list()
            return [m.id for m in models.data]

        try:
            return self._call_with_retry(_do)
        except AIServiceError:
            return []
