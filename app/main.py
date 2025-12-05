from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.v1 import phones
from app.core.redis import redis_client

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await redis_client.init()
    yield
    # Shutdown
    await redis_client.close()

app = FastAPI(
    title="Phone → Address Cache Service",
    description="Микросервис для быстрого кеширования связок телефон-адрес",
    version="1.0.0",
    lifespan=lifespan,  # ← Вот эта строка решает всё!
)

@app.get("/health")
async def health():
    redis_ok = await redis_client.ping()
    return {"status": "ok", "redis": redis_ok}

app.include_router(phones.router, prefix="/api/v1")