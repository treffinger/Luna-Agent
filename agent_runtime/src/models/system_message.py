from typing import Literal

from pydantic import BaseModel


class SystemMessage(BaseModel):
    role: Literal["system"] = "system"
    content: str
