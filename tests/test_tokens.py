"""Tests for agent_stdlib.tokens."""

from agent_stdlib.tokens import estimate_tokens, estimate_messages_tokens


def test_empty_string_returns_zero():
    assert estimate_tokens("") == 0


def test_short_text_returns_at_least_one():
    assert estimate_tokens("Hi") >= 1


def test_longer_text_returns_more_tokens():
    short = estimate_tokens("Hello")
    long = estimate_tokens("Hello " * 100)
    assert long > short


def test_token_estimate_is_positive():
    assert estimate_tokens("The quick brown fox jumps over the lazy dog.") > 0


def test_messages_empty_list():
    # Empty list still has the reply primer overhead (+3)
    assert estimate_messages_tokens([]) == 3


def test_messages_single_system():
    msgs = [{"role": "system", "content": "You are helpful."}]
    tokens = estimate_messages_tokens(msgs)
    # Should be > 0 and include per-message overhead
    assert tokens > estimate_tokens("You are helpful.")


def test_messages_multiple():
    msgs = [
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "4."},
    ]
    total = estimate_messages_tokens(msgs)
    assert total > 0
    # More messages → more tokens
    fewer = estimate_messages_tokens(msgs[:1])
    assert total > fewer


def test_messages_tokens_increases_with_content():
    short_msgs = [{"role": "user", "content": "Hi"}]
    long_msgs = [{"role": "user", "content": "Hi " * 500}]
    assert estimate_messages_tokens(long_msgs) > estimate_messages_tokens(short_msgs)
