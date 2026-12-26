from datetime import datetime

from pydantic import BaseModel


class CalendarEntry(BaseModel):
    agent_id: str
    user_facing_title: str
    cron: str | None
    starts_at: datetime
    multiple_runs: bool
