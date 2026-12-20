from typing import Literal

from pydantic import BaseModel, Field

from clock import Clock


class TriggerEvent(BaseModel):
    type: Literal["start", "cron"]
    timestamp: str = Field(default_factory=Clock.now)
