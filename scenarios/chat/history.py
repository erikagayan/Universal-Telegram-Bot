"""Chat memory. Stores each user's conversation in Redis so the bot remembers the context."""

import json

from storage.redis import client

MAX_MESSAGES = 20
_PREFIX = "chat:history:"


async def get_history(user_id: int) -> list[dict]:
    raw = await client().get(f"{_PREFIX}{user_id}")
    return json.loads(raw) if raw else []


async def save_history(user_id: int, history: list[dict]) -> None:
    await client().set(f"{_PREFIX}{user_id}", json.dumps(history[-MAX_MESSAGES:]))


async def clear_history(user_id: int) -> None:
    await client().delete(f"{_PREFIX}{user_id}")
