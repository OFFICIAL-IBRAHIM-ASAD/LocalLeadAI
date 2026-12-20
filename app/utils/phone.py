import re


def normalize_phone(raw_phone: str) -> str:
    """Converts "+92 336 9399938" -> "923369399938" (digits only)."""
    return re.sub(r"\D", "", raw_phone or "")


def is_mobile_number(normalized_phone: str) -> bool:
    """Pakistani mobile numbers are 92 3XX XXXXXXX (12 digits,
    starting 923). Anything else (051, 042, 021, ...) is a
    landline, which can't have WhatsApp."""
    return normalized_phone.startswith("923") and len(normalized_phone) == 12
