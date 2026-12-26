from datetime import datetime

from pydantic import BaseModel


class ScheduledSubagent(BaseModel):
    agent_id: str
    user_facing_title: str
    cron: str | None
    next_run: datetime
