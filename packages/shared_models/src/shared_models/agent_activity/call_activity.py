from typing import Literal

from pydantic import BaseModel


class CallActivity(BaseModel):
    type: Literal["call"] = "call"
    active: bool
