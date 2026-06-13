import json
from collections.abc import Awaitable, Callable
from typing import TypeVar

import redis.asyncio as redis

from app.core.config import get_settings

T = TypeVar("T")


class Cache:
    def __init__(self) -> None:
        self._client: redis.Redis | None = None

    async def client(self) -> redis.Redis | None:
        if self._client is None:
            try:
                self._client = redis.from_url(get_settings().redis_url, decode_responses=True)
                await self._client.ping()
            except Exception:
                self._client = None
        return self._client

    async def get_or_set(self, key: str, ttl: int, loader: Callable[[], Awaitable[T]]) -> T:
        client = await self.client()
        if client:
            cached = await client.get(key)
            if cached:
                return json.loads(cached)
        value = await loader()
        if client:
            await client.setex(key, ttl, json.dumps(value, ensure_ascii=False))
        return value


cache = Cache()
