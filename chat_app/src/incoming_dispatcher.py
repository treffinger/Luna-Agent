from chat_history import LOGGED_TYPES, ChatLog
from models import IncomingElement
from push import PushNotifier
from stream_hub import StreamHub


class IncomingDispatcher:
    def __init__(self, chat_log: ChatLog, hub: StreamHub, notifier: PushNotifier | None = None) -> None:
        self._chat_log = chat_log
        self._hub = hub
        self._notifier = notifier

    def dispatch(self, element: IncomingElement) -> None:
        seq = self._chat_log.append(element) if isinstance(element, LOGGED_TYPES) else None
        self._hub.publish(element, seq)
        if self._notifier is not None:
            self._notifier.notify(element)
