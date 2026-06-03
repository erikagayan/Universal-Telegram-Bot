import json
from datetime import datetime, timezone

from redis.asyncio import Redis

_COUNTER = "approval:counter"
_redis: Redis | None = None


def init(redis_url: str) -> None:
    global _redis
    _redis = Redis.from_url(
        redis_url, decode_responses=True, socket_connect_timeout=5
    )


async def close() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


async def create(requester_id: int, requester_name: str, text: str) -> int:
    approval_id = await _redis.incr(_COUNTER)
    approval = {
        "id": approval_id,
        "requester_id": requester_id,
        "requester_name": requester_name,
        "text": text,
        "status": "pending",
        "decided_by": None,
        "decided_by_name": None,
        "decided_at": None,
    }
    await _redis.set(f"approval:{approval_id}", json.dumps(approval))
    return approval_id


async def get(approval_id: int) -> dict | None:
    raw = await _redis.get(f"approval:{approval_id}")
    return json.loads(raw) if raw else None


async def decide(
    approval_id: int,
    *,
    boss_id: int,
    boss_name: str,
    approved: bool,
) -> dict | None:
    approval = await get(approval_id)
    if not approval or approval["status"] != "pending":
        return None
    approval["status"] = "approved" if approved else "rejected"
    approval["decided_by"] = boss_id
    approval["decided_by_name"] = boss_name
    approval["decided_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    await _redis.set(f"approval:{approval_id}", json.dumps(approval))
    return approval
