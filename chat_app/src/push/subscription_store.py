import logging
import os
from pathlib import Path
from threading import Lock

from pydantic import TypeAdapter, ValidationError

from models.push import PushSubscription

logger = logging.getLogger(__name__)

SUBSCRIPTIONS_ADAPTER = TypeAdapter(dict[str, PushSubscription])


class SubscriptionStore:
    def __init__(self, path: Path) -> None:
        self._path = path
        self._lock = Lock()
        path.parent.mkdir(parents=True, exist_ok=True)
        self._subscriptions = self._load()

    def all(self) -> list[PushSubscription]:
        with self._lock:
            return list(self._subscriptions.values())

    def upsert(self, subscription: PushSubscription) -> None:
        with self._lock:
            updated = {**self._subscriptions, subscription.endpoint: subscription}
            self._write(updated)
            self._subscriptions = updated

    def remove(self, endpoint: str) -> None:
        with self._lock:
            if endpoint not in self._subscriptions:
                return
            updated = {key: value for key, value in self._subscriptions.items() if key != endpoint}
            self._write(updated)
            self._subscriptions = updated

    def _load(self) -> dict[str, PushSubscription]:
        try:
            return SUBSCRIPTIONS_ADAPTER.validate_json(self._path.read_bytes())
        except FileNotFoundError:
            return {}
        except ValidationError:
            logger.warning("Ignoring the unreadable subscription file %s", self._path)
            return {}

    def _write(self, subscriptions: dict[str, PushSubscription]) -> None:
        temporary = self._path.with_suffix(".tmp")
        temporary.write_bytes(SUBSCRIPTIONS_ADAPTER.dump_json(subscriptions))
        os.replace(temporary, self._path)
