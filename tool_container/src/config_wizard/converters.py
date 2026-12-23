def split_commas(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


def split_pairs(value: str) -> dict[str, str]:
    pairs: dict[str, str] = {}
    for part in split_commas(value):
        key, separator, item = part.partition("=")
        if not separator or not key.strip():
            raise ValueError(f"'{part}' is not of the form key=value.")
        pairs[key.strip()] = item.strip()
    return pairs
