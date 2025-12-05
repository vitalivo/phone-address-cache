from pydantic import BaseModel, field_validator
from app.utils.phone_normalizer import normalize_phone

class PhoneCreate(BaseModel):
    phone: str
    address: str

    @field_validator("phone")
    @classmethod
    def phone_must_be_valid(cls, v: str) -> str:
        return normalize_phone(v)

class PhoneUpdate(BaseModel):
    address: str

class PhoneResponse(BaseModel):
    phone: str
    address: str