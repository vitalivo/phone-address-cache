import re
from typing import Final

PHONE_PATTERN: Final = re.compile(r"^\+?[78]?\s*\(?\d{3}\)?[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}$")

def normalize_phone(phone: str) -> str:
    """Приводит любой российский номер к формату +79991234567"""
    digits = re.sub(r"\D", "", phone.strip())
    if digits.startswith("8") and len(digits) == 11:
        digits = "7" + digits[1:]
    elif digits.startswith("7") and len(digits) == 11:
        pass
    elif len(digits) == 10: 
        digits = "7" + digits
    else:
        raise ValueError("Некорректный формат телефона")

    return f"+{digits}"