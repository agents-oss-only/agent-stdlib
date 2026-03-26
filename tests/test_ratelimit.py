"""Tests for agent_stdlib.ratelimit."""

import time
import threading

import pytest

from agent_stdlib.ratelimit import RateLimiter


def test_raises_on_non_positive_rate():
    with pytest.raises(ValueError):
        RateLimiter(rate=0)
    with pytest.raises(ValueError):
        RateLimiter(rate=-1)


def test_acquire_returns_true():
    limiter = RateLimiter(rate=100)
    assert limiter.acquire() is True


def test_context_manager():
    limiter = RateLimiter(rate=100)
    with limiter:
        pass  # should not raise


def test_burst_allows_multiple_immediate_calls():
    limiter = RateLimiter(rate=10, burst=5)
    # Should be able to acquire 5 tokens immediately (burst capacity).
    for _ in range(5):
        assert limiter.acquire() is True


def test_timeout_returns_false_when_exhausted():
    # Tiny rate, no burst — first call consumes the token.
    limiter = RateLimiter(rate=0.01, burst=1)
    limiter.acquire()  # consume the only token
    # Now the bucket is empty; asking with a short timeout should fail fast.
    result = limiter.acquire(timeout=0.05)
    assert result is False


def test_thread_safety():
    """Multiple threads acquiring tokens should not raise."""
    limiter = RateLimiter(rate=1000, burst=100)
    errors = []

    def worker():
        try:
            limiter.acquire()
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=worker) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == []
