from collections.abc import AsyncGenerator

import redis.asyncio as redis

from app.core.config import get_settings

_redis: redis.Redis | None = None


async def init_redis() -> redis.Redis:
    global _redis
    settings = get_settings()
    _redis = redis.from_url(str(settings.redis_url), decode_responses=True)
    return _redis


async def close_redis() -> None:
    global _redis
    if _redis is not None:
        await _redis.aclose()
        _redis = None


def get_redis() -> redis.Redis:
    if _redis is None:
        raise RuntimeError("Redis is not initialized")
    return _redis


async def redis_dependency() -> AsyncGenerator[redis.Redis, None]:
    yield get_redis()