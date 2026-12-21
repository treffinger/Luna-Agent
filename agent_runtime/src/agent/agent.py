import json
import logging
import time
from queue import Empty, Queue, ShutDown
from threading import Event
from typing import Callable

import litellm
from litellm import CustomStreamWrapper, ModelResponse, completion, stream_chunk_builder
from litellm.exceptions import (
    APIConnectionError,
    BadGatewayError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
    Timeout,
)
from litellm.types.utils import ChatCompletionMessageCustomToolCall, ChatCompletionMessageToolCall
from pydantic import BaseModel
from tenacity import before_sleep_log, retry, retry_if_exception_type, stop_after_attempt, wait_random_exponential

from context_renderer import ContextRenderer
from external_mcp import AgentMcpTools
from loaders import ConfigLoader
from logger import logger
from message_broker import MessageBroker
from models import (
    AgentMessage,
    ContentPart,
    ImageContent,
    SystemMessage,
    TextContent,
    ToolResult,
    TriggerEvent,
    UserMessage,
)
from shared_models.agent_activity import Action
from shared_models.chat_elements import Message, ReadReceipt
from tool_action_mapper import ToolActionMapper
from tools import BaseTool

MAX_IMAGES = 5
TRANSIENT_ERRORS = (
    APIConnectionError,
    BadGatewayError,
    InternalServerError,
    RateLimitError,
    ServiceUnavailableError,
    Timeout,
)

litellm.suppress_debug_info = True


class Agent:
    def __init__(
        self,
        id: str,
        prompt: str,
        tools: list[BaseTool],
        default_recipient: str,
        message_broker: MessageBroker,
        user_id: str | None = None,
        on_activity_change: Callable[[], None] | None = None,
        external_tools: AgentMcpTools | None = None,
    ) -> None:
        self.id = id
        self._user_id = user_id
        self._on_activity_change = on_activity_change
        self._is_busy = False
        self._idle_since: float | None = None
        self._current_action: Action | None = None
        self._reports_action = False
        self._inbox: Queue[Message | TriggerEvent] = Queue()
        self._stopped = Event()
        self._message_broker = message_broker
        self._history: list[BaseModel] = [SystemMessage(content=prompt)]
        self._builtin_tools = tools
        self._tools = tools
        self._external_tools = external_tools
        self._default_recipient = default_recipient
        self._turn_start = 0
        self._message_broker.subscribe(self.id, self.add_message_to_queue)
        self._agent_config = ConfigLoader.load().agent

    @property
    def current_action(self) -> Action | None:
        return self._current_action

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

    def run(self) -> None:
        while True:
            try:
                messages = [self._inbox.get(), *self._drain_inbox()]
            except ShutDown:
                break

            self._set_busy(True)
            try:
                self._run_turn(messages)
            except Exception as e:
                logger.error(f'A turn of agent "{self.id}" failed.', exc_info=e)
            self._set_busy(False)

        for tool in self._builtin_tools:
            tool.close()

        if self._external_tools:
            self._external_tools.close()

    def stop(self) -> None:
        self._stopped.set()
        self._message_broker.unsubscribe(self.id)
        self._inbox.shutdown(immediate=True)

    def add_event_to_queue(self, event: TriggerEvent) -> None:
        self._inbox.put(event)

    def add_message_to_queue(self, message: Message) -> None:
        self._inbox.put(message)

    def _drain_inbox(self) -> list[Message | TriggerEvent]:
        messages = []
        try:
            while True:
                messages.append(self._inbox.get_nowait())
        except (Empty, ShutDown):
            return messages

    def _set_busy(self, is_busy: bool) -> None:
        if not is_busy:
            self._idle_since = time.monotonic()
            self._current_action = None
        self._is_busy = is_busy
        if self._on_activity_change:
            self._on_activity_change()

    def _set_current_action(self, action: Action) -> None:
        if not self._reports_action or action == self._current_action:
            return

        self._current_action = action
        if self._on_activity_change:
            self._on_activity_change()

    def _run_turn(self, messages: list[Message | TriggerEvent]) -> None:
        self._turn_start = len(self._history)
        self._reports_action = False
        self._add_new_messages(messages)
        self._refresh_tools()

        while not self._stopped.is_set():
            self._set_current_action("thinking")
            try:
                response = self._invoke()
            except Exception as e:
                logger.error(f'Agent "{self.id}" could not get a response from the language model.', exc_info=e)
                break

            if self._stopped.is_set():
                break

            self._history.append(response)

            if not response.tool_calls:
                self._deliver_final_response(response.content)
                break

            self._handle_tool_calls(response.tool_calls)
            self._add_new_messages(self._drain_inbox())

    def _refresh_tools(self) -> None:
        if not self._external_tools:
            return

        tools = list(self._builtin_tools)
        names = {tool.name for tool in tools}
        for tool in self._external_tools.tools():
            if tool.name in names:
                logger.warning(f'Skipping the MCP tool "{tool.name}" because another tool has the same name.')
                continue
            names.add(tool.name)
            tools.append(tool)
        self._tools = tools

    def _add_new_messages(self, messages: list[Message | TriggerEvent]) -> None:
        for message in messages:
            if isinstance(message, Message):
                self._reports_action = True
            self._add_to_context(message)

    def _add_to_context(self, message: Message | TriggerEvent) -> None:
        self._history.append(UserMessage(content=ContextRenderer.render_user_message(message)))
        self._send_read_receipt(message)

    def _send_read_receipt(self, message: Message | TriggerEvent) -> None:
        if not isinstance(message, Message) or message.sender_id != self._user_id:
            return

        self._message_broker.publish_chat_element(
            ReadReceipt(sender_id=self.id, recipient_id=message.sender_id, message_id=message.id)
        )

    @retry(
        retry=retry_if_exception_type(TRANSIENT_ERRORS),
        wait=wait_random_exponential(multiplier=2, max=10),
        stop=stop_after_attempt(50),
        before_sleep=before_sleep_log(logger, logging.WARNING),
        reraise=True,
    )
    def _invoke(self) -> AgentMessage:
        stream = completion(
            model=self._agent_config.model,
            messages=self._build_messages(),
            tools=[tool.schema for tool in self._tools],
            reasoning_effort=self._agent_config.reasoning_effort,
            allowed_openai_params=["reasoning_effort"],
            tool_choice="auto",
            stream=True,
            timeout=60,
            api_key=self._agent_config.llm_api_key.get_secret_value(),
            api_base=self._agent_config.endpoint,
        )

        if not isinstance(stream, CustomStreamWrapper):
            raise ValueError

        response = stream_chunk_builder(list(stream))
        if not isinstance(response, ModelResponse):
            raise ValueError

        response_message = response.choices[0].message
        return AgentMessage(
            content=response_message.content,
            tool_calls=response_message.tool_calls or [],
            reasoning_content=getattr(response_message, "reasoning_content", None),
        )

    def _deliver_final_response(self, content: str | None) -> None:
        if not self._message_broker or not content or content.strip() == "NO_REPLY":
            return

        self._message_broker.publish_chat_element(
            Message(sender_id=self.id, recipient_id=self._default_recipient, content=content)
        )

    def _build_messages(self) -> list[dict]:
        messages = []
        for i, message in enumerate(self._history):
            data = message.model_dump()
            if i < self._turn_start or data.get("reasoning_content") is None:
                data.pop("reasoning_content", None)
            messages.append(data)
        return messages

    def _handle_tool_calls(
        self, tool_calls: list[ChatCompletionMessageToolCall | ChatCompletionMessageCustomToolCall]
    ) -> None:
        for call in tool_calls:
            if self._stopped.is_set():
                return

            if not isinstance(call, ChatCompletionMessageToolCall):
                continue

            tool = next((tool for tool in self._tools if tool.name == call.function.name), None)
            if tool is None:
                content = json.dumps({"error": f"Unknown tool: {call.function.name}"})
            else:
                self._set_current_action(ToolActionMapper.map(tool.name))
                content = self._run_tool(tool, call.function.arguments)
                self._set_current_action("thinking")
                logger.info(
                    f'Agent "{self.id}" has triggered tool "{tool.name}" with the following arguments: {call.function.arguments}'
                )
            self._history.append(ToolResult(content=content, tool_call_id=call.id))
            self._prune_images()

    def _run_tool(self, tool: BaseTool, arguments: str) -> str | list[ContentPart]:
        try:
            return tool.run(arguments)
        except Exception as e:
            logger.error(f'Tool "{tool.name}" of agent "{self.id}" failed.', exc_info=e)
            return json.dumps({"error": f"Tool call failed: {e}"})

    def _prune_images(self) -> None:
        remaining = MAX_IMAGES
        for message in reversed(self._history):
            if not isinstance(message, ToolResult) or isinstance(message.content, str):
                continue

            for i in reversed(range(len(message.content))):
                if not isinstance(message.content[i], ImageContent):
                    continue

                if remaining:
                    remaining -= 1
                else:
                    message.content[i] = TextContent(text="[Older image removed from context]")
