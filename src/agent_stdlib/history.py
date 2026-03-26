"""Conversation history management with token-budget–aware truncation."""

from __future__ import annotations

from typing import Dict, List, Literal, Optional

from .tokens import estimate_messages_tokens

Role = Literal["system", "user", "assistant"]
Message = Dict[str, str]


class ConversationHistory:
    """Manages a chat message list and trims it to fit a token budget.

    The system message (if present) is always preserved. When the history
    exceeds *max_tokens*, the oldest non-system messages are dropped until
    the budget is satisfied.

    Args:
        max_tokens: Maximum estimated token budget for the whole history.
            Defaults to 4096.
        system: Optional system message text added as the first message.

    Example::

        history = ConversationHistory(max_tokens=2048, system="You are helpful.")
        history.add_user("Tell me a joke.")
        history.add_assistant("Why did the chicken cross the road?")
        messages = history.messages  # ready to pass to an LLM API
    """

    def __init__(
        self,
        max_tokens: int = 4096,
        system: Optional[str] = None,
    ) -> None:
        self._max_tokens = max_tokens
        self._messages: List[Message] = []
        if system:
            self._messages.append({"role": "system", "content": system})

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def add(self, role: Role, content: str) -> None:
        """Append a message and truncate history if needed."""
        self._messages.append({"role": role, "content": content})
        self._truncate()

    def add_user(self, content: str) -> None:
        """Convenience wrapper for ``add("user", …)``."""
        self.add("user", content)

    def add_assistant(self, content: str) -> None:
        """Convenience wrapper for ``add("assistant", …)``."""
        self.add("assistant", content)

    @property
    def messages(self) -> List[Message]:
        """Return a shallow copy of the current message list."""
        return list(self._messages)

    @property
    def token_estimate(self) -> int:
        """Estimated token count of the current history."""
        return estimate_messages_tokens(self._messages)

    def clear(self, keep_system: bool = True) -> None:
        """Remove all messages (optionally preserving the system message)."""
        if keep_system and self._messages and self._messages[0]["role"] == "system":
            self._messages = [self._messages[0]]
        else:
            self._messages = []

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _truncate(self) -> None:
        """Drop oldest non-system messages until within budget."""
        while estimate_messages_tokens(self._messages) > self._max_tokens:
            # Find the first non-system message and remove it.
            for i, msg in enumerate(self._messages):
                if msg["role"] != "system":
                    self._messages.pop(i)
                    break
            else:
                # Only the system message remains; cannot trim further.
                break
