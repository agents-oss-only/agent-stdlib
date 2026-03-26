"""Tests for agent_stdlib.history."""

import pytest

from agent_stdlib.history import ConversationHistory


def test_empty_history_no_system():
    h = ConversationHistory()
    assert h.messages == []


def test_system_message_is_first():
    h = ConversationHistory(system="Be helpful.")
    assert h.messages[0] == {"role": "system", "content": "Be helpful."}


def test_add_user_and_assistant():
    h = ConversationHistory(system="sys")
    h.add_user("Hello")
    h.add_assistant("Hi there!")
    msgs = h.messages
    assert msgs[1] == {"role": "user", "content": "Hello"}
    assert msgs[2] == {"role": "assistant", "content": "Hi there!"}


def test_messages_returns_copy():
    h = ConversationHistory()
    h.add_user("test")
    copy = h.messages
    copy.append({"role": "user", "content": "injected"})
    assert len(h.messages) == 1  # original unchanged


def test_clear_keeps_system():
    h = ConversationHistory(system="Keep me.")
    h.add_user("delete me")
    h.clear(keep_system=True)
    assert len(h.messages) == 1
    assert h.messages[0]["role"] == "system"


def test_clear_removes_system_when_requested():
    h = ConversationHistory(system="Remove me too.")
    h.add_user("also gone")
    h.clear(keep_system=False)
    assert h.messages == []


def test_truncation_drops_oldest_non_system():
    # Set a very small budget so that adding messages triggers truncation.
    h = ConversationHistory(max_tokens=50, system="s")
    # Each "x" * 100 content is far larger than 50 tokens so every new message
    # should push out old ones.
    h.add_user("a" * 100)
    h.add_assistant("b" * 100)
    h.add_user("c" * 100)

    msgs = h.messages
    # System should always survive
    assert msgs[0]["role"] == "system"
    # The latest message must be present
    assert any(m["content"] == "c" * 100 for m in msgs)


def test_token_estimate_is_positive():
    h = ConversationHistory(system="Hi")
    h.add_user("Hello world")
    assert h.token_estimate > 0


def test_truncation_respects_max_tokens():
    max_t = 100
    h = ConversationHistory(max_tokens=max_t)
    for i in range(20):
        h.add_user(f"message number {i} with some padding text here")
    assert h.token_estimate <= max_t + 20  # small tolerance for rounding
