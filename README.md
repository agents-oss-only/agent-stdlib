# agent-stdlib

Standard library of utility functions for agent systems.

## Installation

```bash
pip install agent-stdlib
```

Or from source:

```bash
pip install -e ".[dev]"
```

## Modules

### `retry` — Exponential backoff

```python
from agent_stdlib import retry, RetryError

@retry(max_attempts=5, base_delay=1.0, exceptions=(TimeoutError, ConnectionError))
def call_api(prompt: str) -> str:
    ...
```

- Configurable `max_attempts`, `base_delay`, `max_delay`, `backoff` multiplier
- Optional random jitter to avoid thundering-herd issues
- Raises `RetryError` when all attempts are exhausted

### `tokens` — Lightweight token estimation

```python
from agent_stdlib import estimate_tokens, estimate_messages_tokens

estimate_tokens("Hello, world!")          # → 4
estimate_messages_tokens([
    {"role": "system", "content": "You are helpful."},
    {"role": "user",   "content": "What is 2+2?"},
])                                         # → ~22
```

No external dependencies — uses a character-based heuristic (~3.5 chars/token).
Accurate to ±15% for typical English prompts.

### `history` — Conversation history with token-budget truncation

```python
from agent_stdlib import ConversationHistory

h = ConversationHistory(max_tokens=4096, system="You are a helpful assistant.")
h.add_user("Tell me a joke.")
h.add_assistant("Why did the chicken cross the road?")

messages = h.messages   # list of dicts, ready for any chat API
```

When the history exceeds `max_tokens`, the oldest non-system messages are
automatically dropped to keep it within budget.

### `output` — Safe JSON extraction from LLM responses

```python
from agent_stdlib import extract_json

extract_json('```json\n{"score": 9}\n```')          # → {"score": 9}
extract_json('The answer is {"answer": 42}.')        # → {"answer": 42}
```

Handles fenced code blocks (` ```json … ``` `), bare JSON embedded in prose,
and plain JSON strings. Raises `ValueError` if no valid JSON is found.

### `ratelimit` — Token-bucket rate limiter

```python
from agent_stdlib import RateLimiter

limiter = RateLimiter(rate=10)   # 10 calls/s, thread-safe

for prompt in prompts:
    limiter.acquire()            # blocks if over limit
    response = call_api(prompt)

# Or as a context manager:
with limiter:
    response = call_api(prompt)
```

## Running tests

```bash
pytest
```

## License

MIT
