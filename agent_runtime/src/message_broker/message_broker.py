import logging
from threading import Event, Thread
from typing import Annotated, Callable

from pika.adapters.blocking_connection import BlockingConnection
from pika.connection import ConnectionParameters
from pika.exceptions import AMQPError
from pika.spec import BasicProperties
from pydantic import BaseModel, Field, TypeAdapter
from tenacity import before_sleep_log, retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from clock import Clock
from logger import logger
from shared_models.chat_elements import ChatElement, ChoiceAnswer, Message

from .communication_policy import CommunicationPolicy

HOST = "message-broker"
STATUS_QUEUE = "status"
CONNECTION_ERRORS = (AMQPError, OSError)
RECONNECT_SECONDS = 5
PUBLISH_ATTEMPTS = 10
INCOMING_CHAT_ELEMENT_ADAPTER = TypeAdapter(Annotated[Message | ChoiceAnswer, Field(discriminator="type")])


class MessageBroker:
    def __init__(self, policy: CommunicationPolicy) -> None:
        self._policy = policy
        self._subscriptions: dict[str, Event] = {}

    @retry(
        retry=retry_if_exception_type(CONNECTION_ERRORS),
        wait=wait_fixed(RECONNECT_SECONDS),
        stop=stop_after_attempt(PUBLISH_ATTEMPTS),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def publish_chat_element(self, element: ChatElement) -> None:
        self._policy.check(element.sender_id, element.recipient_id)

        if isinstance(element, Message):
            element.timestamp = Clock.now()

        self._send(element.recipient_id, element)

    def publish_status(self, status: BaseModel, ttl_seconds: int) -> None:
        self._send(STATUS_QUEUE, status, ttl_seconds)

    def _send(self, queue: str, payload: BaseModel, ttl_seconds: int | None = None) -> None:
        expiration = None if ttl_seconds is None else str(ttl_seconds * 1000)
        with BlockingConnection(ConnectionParameters(HOST)) as conn:
            channel = conn.channel()
            channel.queue_declare(queue, durable=True)
            channel.basic_publish(
                exchange="",
                routing_key=queue,
                body=payload.model_dump_json(),
                properties=BasicProperties(expiration=expiration),
            )

    def subscribe(self, channel_id: str, callback: Callable[[ChatElement], None]) -> None:
        unsubscribed = Event()
        self._subscriptions[channel_id] = unsubscribed
        Thread(target=self._consume, args=(channel_id, callback, unsubscribed), daemon=True).start()

    def unsubscribe(self, channel_id: str) -> None:
        unsubscribed = self._subscriptions.pop(channel_id, None)
        if unsubscribed:
            unsubscribed.set()

    def _consume(self, channel_id: str, callback: Callable[[ChatElement], None], unsubscribed: Event) -> None:
        while not unsubscribed.is_set():
            try:
                self._consume_until_disconnected(channel_id, callback, unsubscribed)
            except CONNECTION_ERRORS as e:
                logger.warning(f'Lost the connection to the message broker for queue "{channel_id}": {e!r}')
            unsubscribed.wait(RECONNECT_SECONDS)

    def _consume_until_disconnected(
        self, channel_id: str, callback: Callable[[ChatElement], None], unsubscribed: Event
    ) -> None:
        def on_message(ch, method, props, body):
            try:
                callback(INCOMING_CHAT_ELEMENT_ADAPTER.validate_json(body))
            except Exception as e:
                logger.error(f'Discarding a message from queue "{channel_id}".', exc_info=e)
                ch.basic_nack(method.delivery_tag, requeue=False)
            else:
                ch.basic_ack(method.delivery_tag)

        with BlockingConnection(ConnectionParameters(HOST)) as conn:
            ch = conn.channel()
            ch.queue_declare(channel_id, durable=True)
            ch.basic_consume(queue=channel_id, on_message_callback=on_message)

            def stop_if_unsubscribed():
                if unsubscribed.is_set():
                    ch.stop_consuming()
                else:
                    conn.call_later(1, stop_if_unsubscribed)

            stop_if_unsubscribed()
            ch.start_consuming()
            if unsubscribed.is_set():
                ch.queue_delete(channel_id)
