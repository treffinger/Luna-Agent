from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Question:
    key: str
    text: str
    default: str | None = None
    secret: bool = False
    choices: tuple[str, ...] | None = None
    convert: Callable[[str], Any] = str
