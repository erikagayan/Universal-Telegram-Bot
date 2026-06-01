"""Chat memory. Stores each user's conversation in Redis so the bot remembers the context."""

import json
from redis.asyncio import Redis

MAX_MESSAGES = 20
_PREFIX = "chat:history:"  # Key name
_redis: Redis | None = None


# Inti Redis
def init(redis_url: str) -> None:
    global _redis
    _redis = Redis.from_url(redis_url, decode_responses=True)


# Close Redis connection
async def close() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


async def get_history(user_id: int) -> list[dict]:
    raw = await _redis.get(f"{_PREFIX}{user_id}")  # Collect the key and read Redis
    return json.loads(raw) if raw else []  # Turning text into a list


async def save_history(user_id: int, history: list[dict]) -> None:
    # history is taken from the handler
    await _redis.set(f"{_PREFIX}{user_id}", json.dumps(history[-MAX_MESSAGES:]))


async def clear_history(user_id: int) -> None:
    await _redis.delete(f"{_PREFIX}{user_id}")
