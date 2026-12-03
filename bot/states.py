"""In-memory FSM состояния диалога по user_id."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DialogState(str, Enum):
    IDLE = "idle"
    WAITING_ALT = "waiting_alt"
    PROCESSING = "processing"


@dataclass
class UserSession:
    state: DialogState = DialogState.IDLE
    crm_rows: list[str] = field(default_factory=list)


class SessionStore:
    """Хранилище сессий пользователей в памяти процесса."""

    def __init__(self) -> None:
        self._sessions: dict[int, UserSession] = {}

    def get(self, user_id: int) -> UserSession:
        if user_id not in self._sessions:
            self._sessions[user_id] = UserSession()
        return self._sessions[user_id]

    def reset(self, user_id: int) -> UserSession:
        session = UserSession()
        self._sessions[user_id] = session
        return session

    def set_state(self, user_id: int, state: DialogState, **extra: Any) -> UserSession:
        session = self.get(user_id)
        session.state = state
        if "crm_rows" in extra:
            session.crm_rows = list(extra["crm_rows"])
        return session


store = SessionStore()
