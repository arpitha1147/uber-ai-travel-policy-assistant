from collections import deque


class ConversationMemory:
    """Stores recent chat turns per session for follow-up context."""

    def __init__(self, max_turns: int = 10):
        self.max_turns = max_turns
        self._sessions: dict[str, deque] = {}

    def _get_session(self, session_id: str) -> deque:
        if session_id not in self._sessions:
            self._sessions[session_id] = deque(maxlen=self.max_turns * 2)
        return self._sessions[session_id]

    def add_message(self, session_id: str, role: str, content: str) -> None:
        self._get_session(session_id).append({"role": role, "content": content})

    def get_history(self, session_id: str) -> list[dict]:
        return list(self._get_session(session_id))

    def clear(self, session_id: str) -> None:
        if session_id in self._sessions:
            self._sessions[session_id].clear()