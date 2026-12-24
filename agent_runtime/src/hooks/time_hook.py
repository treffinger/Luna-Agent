from datetime import datetime
from threading import Event, Thread
from typing import Callable, override

from clock import Clock
from models.events import SubagentEvent

from .base_hook import BaseHook


class TimeHook(BaseHook):
    def __init__(self, time: str) -> None:
        self._target_time = Clock.parse(time)
        self._stopped = Event()

    @override
    def start(self, emit: Callable[[SubagentEvent], None]) -> None:
        Thread(target=self._run, args=(emit,), daemon=True).start()

    @override
    def stop(self) -> None:
        self._stopped.set()

    def _run(self, emit: Callable[[SubagentEvent], None]) -> None:
        if self._stopped.wait((self._target_time - datetime.now(Clock.timezone)).total_seconds()):
            return
        emit(SubagentEvent(type="time"))
