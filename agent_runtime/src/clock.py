from datetime import datetime
from zoneinfo import ZoneInfo

TIMEZONE = ZoneInfo("Europe/Berlin")


class Clock:
    @staticmethod
    def now() -> str:
        return datetime.now(TIMEZONE).strftime("%Y.%m.%d %H:%M:%S")
