PLATFORM_ALIASES = {
    "pc": "PC",
    "steam": "PC",
    "origin": "PC",
    "ea": "PC",
    "ps": "PS4",
    "ps4": "PS4",
    "ps5": "PS4",
    "playstation": "PS4",
    "xbox": "X1",
    "x1": "X1",
    "xsx": "X1",
    "xss": "X1",
}


def normalize_platform(value: str) -> str:
    normalized = value.strip().lower()
    return PLATFORM_ALIASES.get(normalized, normalized.upper())
