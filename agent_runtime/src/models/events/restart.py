from typing import Literal

from .trigger_event import TriggerEvent


class Restart(TriggerEvent[Literal["restart"]]):
    type: Literal["restart"] = "restart"
    instructions: str
