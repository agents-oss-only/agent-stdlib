"""Retry utilities with exponential backoff and jitter."""

import time
import random
import functools
from typing import Callable, Tuple, Type, TypeVar, Union

F = TypeVar("F", bound=Callable)


class RetryError(Exception):
    """Raised when all retry attempts are exhausted."""

    def __init__(self, attempts: int, last_exception: Exception) -> None:
        self.attempts = attempts
        self.last_exception = last_exception
        super().__init__(
            f"Failed after {attempts} attempt(s): {last_exception}"
        )


def retry(
    *,
    max_attempts: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    backoff: float = 2.0,
    jitter: bool = True,
    exceptions: Union[Type[Exception], Tuple[Type[Exception], ...]] = Exception,
) -> Callable[[F], F]:
    """Decorator that retries a function with exponential backoff.

    Args:
        max_attempts: Maximum number of total attempts (including the first).
        base_delay: Initial delay in seconds between attempts.
        max_delay: Maximum delay in seconds between attempts.
        backoff: Multiplicative factor applied to the delay after each failure.
        jitter: If True, add random jitter (up to 25% of delay) to avoid thundering herd.
        exceptions: Exception type(s) that trigger a retry. Other exceptions propagate immediately.

    Raises:
        RetryError: When all attempts are exhausted.

    Example::

        @retry(max_attempts=5, base_delay=0.5, exceptions=(TimeoutError, ConnectionError))
        def call_api(prompt: str) -> str:
            ...
    """

    def decorator(fn: F) -> F:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            delay = base_delay
            last_exc: Exception | None = None

            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except exceptions as exc:  # type: ignore[misc]
                    last_exc = exc
                    if attempt == max_attempts:
                        break
                    sleep_time = min(delay, max_delay)
                    if jitter:
                        sleep_time += random.uniform(0, sleep_time * 0.25)
                    time.sleep(sleep_time)
                    delay *= backoff

            raise RetryError(max_attempts, last_exc)  # type: ignore[arg-type]

        return wrapper  # type: ignore[return-value]

    return decorator
