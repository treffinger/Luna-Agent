import time
from typing import Callable

from shared_models.agent_activity import Action


class ActivityTracker:
    def __init__(self, on_change: Callable[[], None] | None) -> None:
        self._on_change = on_change
        self._is_busy = False
        self._idle_since: float | None = None
        self._current_action: Action | None = None
        self._is_handling_message = False

    @property
    def current_action(self) -> Action | None:
        return self._current_action

    @property
    def is_handling_message(self) -> bool:
        return self._is_handling_message

    @property
    def is_busy(self) -> bool:
        return self._is_busy

    @property
    def seconds_idle(self) -> float | None:
        if self._is_busy:
            return 0
        elif self._idle_since is None:
            return None
        else:
            return time.monotonic() - self._idle_since

    def set_busy(self, is_busy: bool) -> None:
        if not is_busy:
            self._idle_since = time.monotonic()
            self._current_action = None
        self._is_handling_message = False
        self._is_busy = is_busy
        self._notify()

    def set_handling_message(self) -> None:
        if self._is_handling_message:
            return

        self._is_handling_message = True
        self._notify()

    def set_action(self, action: Action) -> None:
        if action == self._current_action:
            return

        self._current_action = action
        self._notify()

    def _notify(self) -> None:
        if self._on_change:
            self._on_change()
