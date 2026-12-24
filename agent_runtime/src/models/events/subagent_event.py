from typing import Literal

from .trigger_event import TriggerEvent


class SubagentEvent(TriggerEvent[Literal["start", "cron", "time"]]):
    type: Literal["start", "cron", "time"]
