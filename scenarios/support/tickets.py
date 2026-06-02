import json

from redis.asyncio import Redis

_COUNTER = "ticket:counter"
_redis: Redis | None = None


def init(redis_url: str) -> None:
    global _redis
    _redis = Redis.from_url(redis_url, decode_responses=True)


async def close() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


async def create(client_id: int, client_name: str, text: str) -> int:
    ticket_id = await _redis.incr(_COUNTER)
    ticket = {
        "id": ticket_id,
        "client_id": client_id,
        "client_name": client_name,
        "text": text,
        "status": "open",
    }
    await _redis.set(f"ticket:{ticket_id}", json.dumps(ticket))
    return ticket_id


async def get(ticket_id: int) -> dict | None:
    raw = await _redis.get(f"ticket:{ticket_id}")
    return json.loads(raw) if raw else None


async def resolve(ticket_id: int) -> None:
    ticket = await get(ticket_id)
    if ticket:
        ticket["status"] = "closed"
        await _redis.set(f"ticket:{ticket_id}", json.dumps(ticket))
