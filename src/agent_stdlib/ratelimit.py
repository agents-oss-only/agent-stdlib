"""Token-bucket rate limiter for API calls."""

from __future__ import annotations

import threading
import time


class RateLimiter:
    """Thread-safe token-bucket rate limiter.

    Limits how many calls can be made per second. Excess callers block until
    a token becomes available (with optional *timeout*).

    Args:
        rate: Maximum number of calls allowed per second.
        burst: Maximum burst capacity (defaults to *rate*). Allows a short
            burst of calls when tokens have accumulated.

    Example::

        limiter = RateLimiter(rate=10)  # 10 calls/s

        for prompt in prompts:
            limiter.acquire()           # blocks if over limit
            response = call_api(prompt)

    Can also be used as a context manager::

        with limiter:
            response = call_api(prompt)
    """

    def __init__(self, rate: float, burst: Optional[float] = None) -> None:  # noqa: F821
        if rate <= 0:
            raise ValueError("rate must be positive")
        self._rate = rate
        self._burst = burst if burst is not None else rate
        self._tokens = self._burst
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def acquire(self, timeout: Optional[float] = None) -> bool:  # noqa: F821
        """Acquire one token, blocking until one is available.

        Args:
            timeout: Maximum seconds to wait. If *None*, waits indefinitely.

        Returns:
            ``True`` if a token was acquired, ``False`` if *timeout* expired.
        """
        deadline = None if timeout is None else time.monotonic() + timeout

        while True:
            with self._lock:
                self._refill()
                if self._tokens >= 1.0:
                    self._tokens -= 1.0
                    return True
                # Calculate how long until next token is available.
                wait = (1.0 - self._tokens) / self._rate

            if deadline is not None and time.monotonic() + wait > deadline:
                return False
            time.sleep(min(wait, 0.05))

    def __enter__(self) -> "RateLimiter":
        self.acquire()
        return self

    def __exit__(self, *_) -> None:
        pass

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _refill(self) -> None:
        """Add tokens based on elapsed time (called with lock held)."""
        now = time.monotonic()
        elapsed = now - self._last_refill
        self._tokens = min(self._burst, self._tokens + elapsed * self._rate)
        self._last_refill = now


# Make Optional importable at module level without requiring typing import.
from typing import Optional  # noqa: E402 (kept at bottom to avoid circular)
