from redis.asyncio import Redis, from_url

from app.core.config import settings

redis_client: Redis = from_url(settings.redis_url, decode_responses=True)

LINK_CACHE_PREFIX = "link:"


async def get_cached_long_url(short_code: str) -> str | None:
    return await redis_client.get(LINK_CACHE_PREFIX + short_code)


async def set_cached_long_url(short_code: str, long_url: str) -> None:
    await redis_client.set(LINK_CACHE_PREFIX + short_code, long_url)


async def invalidate_cached_long_url(short_code: str) -> None:
    await redis_client.delete(LINK_CACHE_PREFIX + short_code)
