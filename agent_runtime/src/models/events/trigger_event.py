from pydantic import BaseModel, Field

from clock import Clock


class TriggerEvent[T: str](BaseModel):
    type: T
    timestamp: str = Field(default_factory=Clock.now)
