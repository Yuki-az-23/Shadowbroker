from collections import deque
from models import ChatMessage

_MAX_PER_USER = 50
_sessions: dict[int, deque[ChatMessage]] = {}


def get_history(chat_id: int) -> list[ChatMessage]:
    return list(_sessions.get(chat_id, []))


def add_message(chat_id: int, message: ChatMessage) -> None:
    if chat_id not in _sessions:
        _sessions[chat_id] = deque(maxlen=_MAX_PER_USER)
    _sessions[chat_id].append(message)


def clear(chat_id: int) -> None:
    _sessions.pop(chat_id, None)