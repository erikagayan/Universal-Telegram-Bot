import os

os.environ.setdefault("BOT_TOKEN", "test-token")
os.environ.setdefault("LLM_API_KEY", "test-key")
os.environ.setdefault("WEBHOOK_URL", "https://test.example.com")

import fakeredis.aioredis
import pytest


@pytest.fixture
async def redis():
    from storage import redis as redis_store

    redis_store._redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
    yield
    await redis_store.close()
