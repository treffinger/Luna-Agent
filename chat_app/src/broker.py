import logging
import time
from threading import Thread
from typing import Annotated, Callable

from pika.adapters.blocking_connection import BlockingConnection
from pika.connection import ConnectionParameters
from pika.exceptions import AMQPError
from pika.spec import BasicProperties
from pydantic import Field, TypeAdapter

from clock import Clock
from models import IncomingElement
from shared_models.chat_elements import Message
from shared_models.mcp_auth import McpAuthRequest

OUTGOING_QUEUE = "00000000-0000-0000-0000-000000000000"
INCOMING_QUEUE = "11111111-1111-1111-1111-111111111111"
ACTIVITY_QUEUE = "agent-activity"
MCP_AUTH_QUEUE = "mcp-auth"
MCP_AUTH_TTL_SECONDS = 60
HOST = "message-broker"
CONNECTION_ERRORS = (AMQPError, OSError)
RECONNECT_SECONDS = 5
INCOMING_ADAPTER = TypeAdapter(Annotated[IncomingElement, Field(discriminator="type")])

logger = logging.getLogger(__name__)


def publish(message: Message) -> None:
    message.timestamp = Clock.now()
    _send(OUTGOING_QUEUE, message.model_dump_json())


def publish_mcp_auth(request: McpAuthRequest) -> None:
    properties = BasicProperties(expiration=str(MCP_AUTH_TTL_SECONDS * 1000))
    _send(MCP_AUTH_QUEUE, request.model_dump_json(), properties)


def _send(queue: str, body: str, properties: BasicProperties | None = None) -> None:
    conn = BlockingConnection(ConnectionParameters(HOST))
    try:
        ch = conn.channel()
        ch.queue_declare(queue, durable=True)
        ch.basic_publish(exchange="", routing_key=queue, body=body, properties=properties)
    finally:
        conn.close()


def subscribe(callback: Callable[[IncomingElement], None]) -> None:
    Thread(target=_consume, args=(callback,), daemon=True).start()


def _consume(callback: Callable[[IncomingElement], None]) -> None:
    while True:
        try:
            _consume_until_disconnected(callback)
        except CONNECTION_ERRORS as error:
            logger.warning("Lost the connection to the message broker: %r", error)
        time.sleep(RECONNECT_SECONDS)


def _consume_until_disconnected(callback: Callable[[IncomingElement], None]) -> None:
    def on_message(ch, method, props, body):
        try:
            callback(INCOMING_ADAPTER.validate_json(body))
        except Exception:
            logger.exception("Discarding a message from queue %s", method.routing_key)
            ch.basic_nack(method.delivery_tag, requeue=False)
        else:
            ch.basic_ack(method.delivery_tag)

    with BlockingConnection(ConnectionParameters(HOST)) as conn:
        ch = conn.channel()
        for queue in (INCOMING_QUEUE, ACTIVITY_QUEUE):
            ch.queue_declare(queue, durable=True)
            ch.basic_consume(queue=queue, on_message_callback=on_message)
        ch.start_consuming()
