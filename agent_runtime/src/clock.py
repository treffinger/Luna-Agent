from datetime import date, datetime
from zoneinfo import ZoneInfo

TIMEZONE = ZoneInfo("Europe/Berlin")


class Clock:
    @staticmethod
    def now() -> str:
        return datetime.now(TIMEZONE).strftime("%Y.%m.%d %H:%M:%S")

    @staticmethod
    def parse(time: str) -> datetime:
        try:
            date.fromisoformat(time)
        except ValueError:
            parsed = datetime.fromisoformat(time)
            return parsed if parsed.tzinfo else parsed.replace(tzinfo=TIMEZONE)
        raise ValueError(f"The time of day is missing: {time}")
