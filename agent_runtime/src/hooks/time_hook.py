from datetime import datetime
from threading import Event, Thread
from typing import Callable, override

from clock import TIMEZONE, Clock
from models import TriggerEvent

from .base_hook import BaseHook


class TimeHook(BaseHook):
    def __init__(self, time: str) -> None:
        self._target_time = Clock.parse(time)
        self._stopped = Event()

    @override
    def start(self, emit: Callable[[TriggerEvent], None]) -> None:
        Thread(target=self._run, args=(emit,), daemon=True).start()

    @override
    def stop(self) -> None:
        self._stopped.set()

    def _run(self, emit: Callable[[TriggerEvent], None]) -> None:
        if self._stopped.wait((self._target_time - datetime.now(TIMEZONE)).total_seconds()):
            return
        emit(TriggerEvent(type="time"))
