import time
from threading import Lock

VISIBLE_FOR_SECONDS = 45


class PresenceTracker:
    def __init__(self) -> None:
        self._visible_since: dict[str, float] = {}
        self._lock = Lock()

    def report(self, client_id: str, visible: bool) -> None:
        with self._lock:
            if visible:
                self._visible_since[client_id] = time.monotonic()
            else:
                self._visible_since.pop(client_id, None)

    def is_watched(self) -> bool:
        threshold = time.monotonic() - VISIBLE_FOR_SECONDS
        with self._lock:
            self._visible_since = {
                client_id: seen for client_id, seen in self._visible_since.items() if seen >= threshold
            }
            return bool(self._visible_since)
