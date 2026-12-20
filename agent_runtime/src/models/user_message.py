from typing import Literal

from pydantic import BaseModel


class UserMessage(BaseModel):
    role: Literal["user"] = "user"
    content: str
