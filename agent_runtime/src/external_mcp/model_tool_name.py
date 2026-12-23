import hashlib
import re

MAX_LENGTH = 64
HASH_LENGTH = 8
INVALID_CHARACTERS = re.compile(r"[^A-Za-z0-9_-]")


def model_tool_name(server: str, tool: str) -> str:
    name = INVALID_CHARACTERS.sub("_", f"{server}__{tool}")
    if len(name) <= MAX_LENGTH:
        return name

    digest = hashlib.sha256(f"{server}\0{tool}".encode()).hexdigest()[:HASH_LENGTH]
    return f"{name[: MAX_LENGTH - HASH_LENGTH - 1]}_{digest}"
