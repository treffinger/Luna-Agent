from datetime import datetime
from threading import Event, Thread
from typing import Callable, override

from croniter import croniter

from clock import TIMEZONE
from models import TriggerEvent

from .base_hook import BaseHook


class CronHook(BaseHook):
    def __init__(self, expression: str) -> None:
        self._expression = expression
        self._stopped = Event()

    @override
    def start(self, emit: Callable[[TriggerEvent], None]) -> None:
        Thread(target=self._run, args=(emit,), daemon=True).start()

    @override
    def stop(self) -> None:
        self._stopped.set()

    def _run(self, emit: Callable[[TriggerEvent], None]) -> None:
        schedule = croniter(self._expression, datetime.now(TIMEZONE))
        while True:
            next_run = schedule.get_next(datetime)
            if self._stopped.wait((next_run - datetime.now(TIMEZONE)).total_seconds()):
                return
            emit(TriggerEvent(type="cron"))
