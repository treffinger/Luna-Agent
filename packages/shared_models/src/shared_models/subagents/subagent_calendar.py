from datetime import datetime

from pydantic import BaseModel

from .calendar_entry import CalendarEntry


class SubagentCalendar(BaseModel):
    now: datetime
    entries: list[CalendarEntry]
