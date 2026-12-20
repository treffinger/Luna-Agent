import json
import logging
from concurrent.futures import ThreadPoolExecutor

from pywebpush import WebPushException, webpush

from models import IncomingElement
from models.push import PushSubscription
from shared_models.chat_elements import Message, MessageReaction

from .notification_builder import NotificationBuilder
from .presence_tracker import PresenceTracker
from .subscription_store import SubscriptionStore
from .vapid_keys import VapidKeys

logger = logging.getLogger(__name__)

TTL_SECONDS = 24 * 60 * 60
REQUEST_TIMEOUT_SECONDS = 10
GONE_STATUS_CODES = frozenset({404, 410})


class PushNotifier:
    def __init__(
        self,
        contact: str,
        keys: VapidKeys,
        store: SubscriptionStore,
        presence: PresenceTracker,
        builder: NotificationBuilder,
    ) -> None:
        self._contact = contact
        self._keys = keys
        self._store = store
        self._presence = presence
        self._builder = builder
        self._executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="push")

    def notify(self, element: IncomingElement) -> None:
        if not isinstance(element, (Message, MessageReaction)) or self._presence.is_watched():
            return
        subscriptions = self._store.all()
        if not subscriptions:
            return
        payload = json.dumps(self._builder.build(element), ensure_ascii=False)
        for subscription in subscriptions:
            self._executor.submit(self._send, subscription, payload)

    def _send(self, subscription: PushSubscription, payload: str) -> None:
        try:
            webpush(
                subscription_info=subscription.model_dump(),
                data=payload,
                vapid_private_key=self._keys.vapid,
                vapid_claims={"sub": self._contact},
                ttl=TTL_SECONDS,
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except WebPushException as error:
            status = error.response.status_code if error.response is not None else None
            if status in GONE_STATUS_CODES:
                self._store.remove(subscription.endpoint)
            else:
                logger.warning("Push to %s failed: %s", subscription.endpoint, error)
        except Exception:
            logger.exception("Push to %s failed", subscription.endpoint)
