import random
import time
from datetime import timedelta
from threading import Thread
from typing import Callable


class HeartbeatHook:
    def __init__(self, min_interval: timedelta, max_interval: timedelta) -> None:
        self._min_seconds = min_interval.total_seconds()
        self._max_seconds = max_interval.total_seconds()

    def start(self, fire: Callable[[], None]) -> None:
        Thread(target=self._run, args=(fire,), daemon=True).start()

    def _run(self, fire: Callable[[], None]) -> None:
        while True:
            time.sleep(random.uniform(self._min_seconds, self._max_seconds))
            fire()
