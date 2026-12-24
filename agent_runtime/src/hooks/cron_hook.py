from datetime import datetime
from threading import Event, Thread
from typing import Callable, override

from croniter import croniter

from clock import Clock
from models.events import SubagentEvent

from .base_hook import BaseHook


class CronHook(BaseHook):
    def __init__(self, expression: str) -> None:
        self._expression = expression
        self._stopped = Event()

    @override
    def start(self, emit: Callable[[SubagentEvent], None]) -> None:
        Thread(target=self._run, args=(emit,), daemon=True).start()

    @override
    def stop(self) -> None:
        self._stopped.set()

    def _run(self, emit: Callable[[SubagentEvent], None]) -> None:
        schedule = croniter(self._expression, datetime.now(Clock.timezone))
        while True:
            next_run = schedule.get_next(datetime)
            if self._stopped.wait((next_run - datetime.now(Clock.timezone)).total_seconds()):
                return
            emit(SubagentEvent(type="cron"))
