from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from app.core.redis import redis_client
from app.models.phone import PhoneUpdate, PhoneResponse
from app.core.config import settings
from app.utils.phone_normalizer import normalize_phone

router = APIRouter(prefix="/phones", tags=["phones"])

KEY_PREFIX = "phone:"

async def get_redis() -> Redis:
    if not redis_client.client:
        await redis_client.init()
    return redis_client.client

@router.get("/{phone}", response_model=PhoneResponse)
async def get_address(phone: str, redis: Redis = Depends(get_redis)):
    try:
        normalized = normalize_phone(phone)
    except ValueError:
        raise HTTPException(status_code=422, detail="Некорректный формат телефона")

    key = f"{KEY_PREFIX}{normalized}"
    address = await redis.get(key)
    if not address:
        raise HTTPException(status_code=404, detail="Телефон не найден")
    
    return PhoneResponse(phone=normalized, address=address)

@router.put("/{phone}", response_model=PhoneResponse)
async def upsert_phone(phone: str, payload: PhoneUpdate, redis: Redis = Depends(get_redis)):
    try:
        normalized = normalize_phone(phone)
    except ValueError:
        raise HTTPException(status_code=422, detail="Некорректный формат телефона")

    key = f"{KEY_PREFIX}{normalized}"
    existed = await redis_client.client and await redis.exists(key)

    await redis.set(key, payload.address, ex=settings.CACHE_TTL_DAYS * 24 * 3600)

    status_code = status.HTTP_201_CREATED if not existed else status.HTTP_200_OK
    return JSONResponse(
        content=PhoneResponse(phone=normalized, address=payload.address).model_dump(),
        status_code=status_code
    )

@router.patch("/{phone}", response_model=PhoneResponse)
async def update_address(phone: str, payload: PhoneUpdate, redis: Redis = Depends(get_redis)):
    try:
        normalized = normalize_phone(phone)
    except ValueError:
        raise HTTPException(status_code=422, detail="Некорректный формат телефона")

    key = f"{KEY_PREFIX}{normalized}"
    if not await redis.exists(key):
        raise HTTPException(status_code=404, detail="Телефон не найден")

    await redis.set(key, payload.address, ex=settings.CACHE_TTL_DAYS * 24 * 3600)
    return PhoneResponse(phone=normalized, address=payload.address)

@router.delete("/{phone}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_phone(phone: str, redis: Redis = Depends(get_redis)):
    try:
        normalized = normalize_phone(phone)
    except ValueError:
        raise HTTPException(status_code=422, detail="Некорректный формат телефона")

    key = f"{KEY_PREFIX}{normalized}"
    deleted = await redis.delete(key)
    if not deleted:
        raise HTTPException(status_code=404, detail="Телефон не найден")