import redis.asyncio as redis
from app.core.config import settings
from contextlib import asynccontextmanager

class RedisClient:
    def __init__(self):
        self.client: redis.Redis | None = None

    async def init(self):
        self.client = redis.from_url(settings.REDIS_URL, decode_responses=True)

    async def close(self):
        if self.client:
            await self.client.close()

    async def ping(self) -> bool:
        try:
            return await self.client.ping()
        except:
            return False

redis_client = RedisClient()

@asynccontextmanager
async def get_redis() -> redis.Redis:
    if not redis_client.client:
        await redis_client.init()
    yield redis_client.client