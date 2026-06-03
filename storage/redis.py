from redis.asyncio import Redis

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


def client() -> Redis:
    if _redis is None:
        raise RuntimeError("Redis is not initialized")
    return _redis
