from datetime import datetime
from zoneinfo import ZoneInfo


class Clock:
    timezone = ZoneInfo("UTC")

    @classmethod
    def now(cls) -> str:
        return datetime.now(cls.timezone).strftime("%Y.%m.%d %H:%M:%S")
