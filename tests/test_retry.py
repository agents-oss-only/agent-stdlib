"""Tests for agent_stdlib.retry."""

import pytest
from unittest.mock import patch

from agent_stdlib.retry import retry, RetryError


def test_succeeds_on_first_attempt():
    calls = []

    @retry(max_attempts=3)
    def fn():
        calls.append(1)
        return "ok"

    assert fn() == "ok"
    assert len(calls) == 1


def test_retries_and_succeeds():
    calls = []

    @retry(max_attempts=3, base_delay=0)
    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise ValueError("not yet")
        return "done"

    with patch("time.sleep"):
        result = fn()

    assert result == "done"
    assert len(calls) == 3


def test_raises_retry_error_after_max_attempts():
    @retry(max_attempts=3, base_delay=0)
    def fn():
        raise RuntimeError("boom")

    with patch("time.sleep"):
        with pytest.raises(RetryError) as exc_info:
            fn()

    assert exc_info.value.attempts == 3
    assert isinstance(exc_info.value.last_exception, RuntimeError)


def test_non_matching_exception_propagates_immediately():
    calls = []

    @retry(max_attempts=5, base_delay=0, exceptions=ValueError)
    def fn():
        calls.append(1)
        raise TypeError("unexpected")

    with pytest.raises(TypeError):
        fn()

    assert len(calls) == 1  # did not retry


def test_retry_error_message():
    @retry(max_attempts=2, base_delay=0)
    def fn():
        raise ValueError("orig")

    with patch("time.sleep"):
        with pytest.raises(RetryError) as exc_info:
            fn()

    assert "2 attempt" in str(exc_info.value)
    assert "orig" in str(exc_info.value)


def test_tuple_of_exceptions():
    calls = []

    @retry(max_attempts=4, base_delay=0, exceptions=(ValueError, KeyError))
    def fn():
        calls.append(1)
        if len(calls) == 1:
            raise ValueError("v")
        if len(calls) == 2:
            raise KeyError("k")
        return "ok"

    with patch("time.sleep"):
        result = fn()

    assert result == "ok"
    assert len(calls) == 3
