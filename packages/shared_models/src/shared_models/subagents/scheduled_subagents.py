from datetime import datetime

from pydantic import BaseModel

from .scheduled_subagent import ScheduledSubagent


class ScheduledSubagents(BaseModel):
    now: datetime
    subagents: list[ScheduledSubagent]
