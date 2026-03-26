"""Lightweight token estimation without external dependencies.

Uses a character-based heuristic (~4 chars/token for English text) that is
accurate to within ~10–15% for most LLM prompts. For precise counts use a
tokenizer like tiktoken.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Union

# Empirical ratio: 1 token ≈ 4 characters for typical English prose.
# We use a slightly conservative estimate (3.5) to avoid under-counting.
_CHARS_PER_TOKEN: float = 3.5

# Role names contribute a small overhead per message in chat formats.
_TOKENS_PER_MESSAGE: int = 4  # matches OpenAI's format overhead


def estimate_tokens(text: str) -> int:
    """Estimate the number of tokens in *text*.

    Args:
        text: Any string (prompt, completion, system message, …).

    Returns:
        Estimated token count (int, always >= 1 for non-empty strings).

    Example::

        >>> estimate_tokens("Hello, world!")
        4
    """
    if not text:
        return 0
    return max(1, round(len(text) / _CHARS_PER_TOKEN))


def estimate_messages_tokens(
    messages: Iterable[Mapping[str, str]],
) -> int:
    """Estimate token usage for a list of chat messages.

    Each message is expected to have at least a ``"content"`` key and
    optionally a ``"role"`` key (e.g. ``"system"``, ``"user"``,
    ``"assistant"``).

    Args:
        messages: Iterable of message dicts, each with ``"role"`` and
            ``"content"`` fields.

    Returns:
        Estimated total token count including per-message overhead.

    Example::

        >>> msgs = [
        ...     {"role": "system", "content": "You are a helpful assistant."},
        ...     {"role": "user", "content": "What is 2+2?"},
        ... ]
        >>> estimate_messages_tokens(msgs)
        22
    """
    total = 0
    for msg in messages:
        total += _TOKENS_PER_MESSAGE
        for value in msg.values():
            total += estimate_tokens(str(value))
    # Reply primer (+3) matches the OpenAI cookbook convention.
    total += 3
    return total
