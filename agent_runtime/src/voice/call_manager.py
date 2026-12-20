import re
from threading import Lock, Thread
from typing import Callable
from uuid import uuid4

from message_broker import MessageBroker
from shared_models.config import PhoneConfig
from voice.ari_client import AriClient
from voice.call import Call

PHONE_NUMBER_PATTERN = re.compile(r"\+[1-9]\d{6,14}")


class CallManager:
    def __init__(
        self, config: PhoneConfig, ari: AriClient, message_broker: MessageBroker, on_change: Callable[[], None]
    ) -> None:
        self._config = config
        self._ari = ari
        self._message_broker = message_broker
        self._on_change = on_change
        self._line = Lock()

    @property
    def is_call_active(self) -> bool:
        return self._line.locked()

    def start(self) -> None:
        self._ari.start()

    def start_call(self, phone_number: str, task: str, requester_id: str) -> str:
        phone_number = re.sub(r"[\s-]", "", phone_number)
        if not PHONE_NUMBER_PATTERN.fullmatch(phone_number):
            raise ValueError("Invalid phone number. Use the international format, e.g. +4930123456.")
        if not self._is_allowed(phone_number):
            raise ValueError("This number is not on the list of allowed numbers.")
        if not self._ari.is_connected:
            raise ValueError("The phone system is not available.")
        if not self._line.acquire(blocking=False):
            raise ValueError("Another call is in progress. Try again later.")

        call_id = str(uuid4())
        call = Call(call_id, phone_number, task, requester_id, self._config, self._ari, self._message_broker)
        Thread(target=self._run, args=(call,), daemon=True).start()
        self._on_change()
        return call_id

    def _run(self, call: Call) -> None:
        try:
            call.run()
        finally:
            self._line.release()
            self._on_change()

    def _is_allowed(self, phone_number: str) -> bool:
        return any(
            phone_number.startswith(entry[:-1]) if entry.endswith("*") else phone_number == entry
            for entry in self._config.allowed_numbers
        )
