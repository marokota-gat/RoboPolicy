"""
Redis Streams infrastructure for the external agent integration layer (Epic 5).

This module provides only the stream/consumer-group setup primitives.
Business logic (dual-write, validation, outbound worker) is implemented by the Backend engineer.
"""

import redis.asyncio as aioredis

from app.config import settings


async def get_redis_client() -> aioredis.Redis:
    return aioredis.from_url(settings.redis_url, decode_responses=True)


async def ensure_stream_groups(client: aioredis.Redis) -> None:
    """Create streams and consumer groups if they do not yet exist."""
    streams = [settings.redis_stream_outbound, settings.redis_stream_inbound]
    group = settings.redis_stream_consumer_group

    for stream in streams:
        try:
            await client.xgroup_create(stream, group, id="0", mkstream=True)
        except aioredis.ResponseError as exc:
            if "BUSYGROUP" not in str(exc):
                raise


async def init_streams() -> None:
    """Call once at application startup to ensure streams and groups exist."""
    client = await get_redis_client()
    try:
        await ensure_stream_groups(client)
    finally:
        await client.aclose()
