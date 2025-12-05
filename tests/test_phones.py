import pytest
import asyncio
from httpx import AsyncClient
from app.main import app
from app.core.redis import redis_client
from app.utils.phone_normalizer import normalize_phone


@pytest.fixture(autouse=True, scope="function")
async def ensure_redis():
    # Гарантируем, что Redis подключён и чистый перед каждым тестом
    await redis_client.init()
    await redis_client.client.flushdb()
    yield
    # На всякий случай чистим ещё раз после теста
    await redis_client.client.flushdb()


@pytest.mark.asyncio
async def test_full_flow():
    async with AsyncClient(app=app, base_url="http://test") as client:
        phone_raw = "8 (999) 123-45-67"
        phone_norm = normalize_phone(phone_raw)
        addr1 = "Москва, Тверская 1"
        addr2 = "СПб, Невский 100"

        # 1. GET — не найдено
        r = await client.get(f"/api/v1/phones/{phone_raw}")
        assert r.status_code == 404

        # 2. PUT — создание
        r = await client.put(
            f"/api/v1/phones/{phone_raw}",
            json={"address": addr1}
        )
        assert r.status_code == 201
        assert r.json()["phone"] == phone_norm
        assert r.json()["address"] == addr1

        # 3. GET — найдено
        r = await client.get(f"/api/v1/phones/{phone_raw}")
        assert r.status_code == 200
        assert r.json()["address"] == addr1

        # 4. PATCH — обновление
        r = await client.patch(
            f"/api/v1/phones/{phone_raw}",
            json={"address": addr2}
        )
        assert r.status_code == 200
        assert r.json()["address"] == addr2

        # 5. DELETE
        r = await client.delete(f"/api/v1/phones/{phone_raw}")
        assert r.status_code == 204

        # 6. GET после удаления
        r = await client.get(f"/api/v1/phones/{phone_raw}")
        assert r.status_code == 404


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(app=app, base_url="http://test") as client:
        r = await client.get("/health")
        assert r.status_code == 200
        assert r.json()["status"] == "ok"
        assert r.json()["redis"] is True


@pytest.mark.asyncio
async def test_invalid_phone():
    async with AsyncClient(app=app, base_url="http://test") as client:
        r = await client.put(
            "/api/v1/phones/12345",
            json={"address": "test"}
        )
        assert r.status_code == 422