import logging
import time
from threading import Thread
from typing import Callable

from pika.adapters.blocking_connection import BlockingConnection
from pika.connection import ConnectionParameters
from pika.exceptions import AMQPError
from pika.spec import BasicProperties
from pydantic import BaseModel
from tenacity import before_sleep_log, retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from clock import Clock
from communication import CommunicationPolicy
from logger import logger
from shared_models.chat_elements import ChatElement, Message

HOST = "message-broker"
ACTIVITY_QUEUE = "agent-activity"
CONNECTION_ERRORS = (AMQPError, OSError)
RECONNECT_SECONDS = 5
PUBLISH_ATTEMPTS = 10


class MessageBroker:
    def __init__(self, policy: CommunicationPolicy) -> None:
        self._policy = policy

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
        self._send(ACTIVITY_QUEUE, status, ttl_seconds)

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

    def subscribe(self, channel_id: str, callback: Callable[[Message], None]) -> None:
        Thread(target=self._consume, args=(channel_id, callback), daemon=True).start()

    def _consume(self, channel_id: str, callback: Callable[[Message], None]) -> None:
        while True:
            try:
                self._consume_until_disconnected(channel_id, callback)
            except CONNECTION_ERRORS as e:
                logger.warning(f'Lost the connection to the message broker for queue "{channel_id}": {e!r}')
            time.sleep(RECONNECT_SECONDS)

    def _consume_until_disconnected(self, channel_id: str, callback: Callable[[Message], None]) -> None:
        def on_message(ch, method, props, body):
            try:
                callback(Message.model_validate_json(body))
            except Exception as e:
                logger.error(f'Discarding a message from queue "{channel_id}".', exc_info=e)
                ch.basic_nack(method.delivery_tag, requeue=False)
            else:
                ch.basic_ack(method.delivery_tag)

        with BlockingConnection(ConnectionParameters(HOST)) as conn:
            ch = conn.channel()
            ch.queue_declare(channel_id, durable=True)
            ch.basic_consume(queue=channel_id, on_message_callback=on_message)
            ch.start_consuming()
