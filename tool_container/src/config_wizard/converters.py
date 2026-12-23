def split_commas(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]
