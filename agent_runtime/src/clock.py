from datetime import date, datetime
from zoneinfo import ZoneInfo


class Clock:
    timezone = ZoneInfo("UTC")

    @classmethod
    def now(cls) -> str:
        return datetime.now(cls.timezone).strftime("%Y.%m.%d %H:%M:%S")

    @classmethod
    def parse(cls, time: str) -> datetime:
        try:
            date.fromisoformat(time)
        except ValueError:
            parsed = datetime.fromisoformat(time)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=cls.timezone)
        raise ValueError(f"The time of day is missing: {time}")
