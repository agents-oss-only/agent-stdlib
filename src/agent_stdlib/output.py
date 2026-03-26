"""Structured output parsing — safe JSON extraction from LLM responses."""

from __future__ import annotations

import json
import re
from typing import Any, Optional


# Matches ```json ... ``` or ``` ... ``` fenced code blocks.
_FENCE_RE = re.compile(
    r"```(?:json)?\s*\n?(.*?)\n?```",
    re.DOTALL | re.IGNORECASE,
)

# Matches the first {...} or [...] block in the string.
_BARE_JSON_RE = re.compile(r"(\{.*\}|\[.*\])", re.DOTALL)


def extract_json(text: str) -> Any:
    """Extract and parse the first JSON value from an LLM response.

    Handles three common LLM output patterns in order of preference:

    1. A fenced code block (```json … ``` or plain ``` … ```).
    2. A bare JSON object or array embedded in prose.
    3. The entire *text* as JSON (after stripping whitespace).

    Args:
        text: Raw LLM response text.

    Returns:
        Parsed Python object (dict, list, str, int, float, bool, or None).

    Raises:
        ValueError: If no valid JSON can be found in *text*.

    Example::

        >>> extract_json('Sure! Here is the result:\\n```json\\n{"score": 9}\\n```')
        {'score': 9}
        >>> extract_json('The answer is {"answer": 42}.')
        {'answer': 42}
    """
    # 1. Try fenced code block first.
    fence_match = _FENCE_RE.search(text)
    if fence_match:
        candidate = fence_match.group(1).strip()
        parsed = _try_parse(candidate)
        if parsed is not _SENTINEL:
            return parsed

    # 2. Try bare JSON block.
    bare_match = _BARE_JSON_RE.search(text)
    if bare_match:
        candidate = bare_match.group(1).strip()
        parsed = _try_parse(candidate)
        if parsed is not _SENTINEL:
            return parsed

    # 3. Try the whole text.
    parsed = _try_parse(text.strip())
    if parsed is not _SENTINEL:
        return parsed

    raise ValueError(f"No valid JSON found in response: {text[:200]!r}")


# Sentinel to distinguish a successful None parse from "not found".
_SENTINEL = object()


def _try_parse(text: str) -> Any:
    try:
        return json.loads(text)
    except (json.JSONDecodeError, ValueError):
        return _SENTINEL
