
from __future__ import annotations

from dataclasses import dataclass
from domain.entities import UserProfile


@dataclass
class SessionState:
    current_user: UserProfile | None = None

    def is_logged_in(self) -> bool:
        return self.current_user is not None

    def logout(self) -> None:
        self.current_user = None
