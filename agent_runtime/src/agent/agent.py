import json
from queue import Empty, Queue, ShutDown
from threading import Event
from typing import Callable

from litellm.exceptions import ContextWindowExceededError
from litellm.types.utils import ChatCompletionMessageCustomToolCall, ChatCompletionMessageToolCall

from context_renderer import ContextRenderer
from external_mcp import AgentMcpTools
from logger import logger
from message_broker import MessageBroker
from models import ToolResult, UserMessage
from models.events import Heartbeat, Restart, TriggerEvent
from models.history import Expiry
from models.language_model import Completion
from persistence import AgentStore
from shared_models.agent_activity import Action
from shared_models.chat_elements import ChatElement, Message, ReadReceipt
from tool_action_mapper import ToolActionMapper
from tools import BaseTool

from .activity_tracker import ActivityTracker
from .context_compressor import ContextCompressor
from .context_history import ContextHistory
from .language_model import LanguageModel
from .toolbox import Toolbox


class Agent:
    def __init__(
        self,
        id: str,
        prompt: str,
        tools: list[BaseTool],
        default_recipient: str,
        message_broker: MessageBroker,
        language_model: LanguageModel,
        compressor: ContextCompressor,
        store: AgentStore,
        user_id: str | None = None,
        on_activity_change: Callable[[], None] | None = None,
        external_tools: AgentMcpTools | None = None,
    ) -> None:
        self.id = id
        self._user_id = user_id
        self._default_recipient = default_recipient
        self._message_broker = message_broker
        self._language_model = language_model
        self._compressor = compressor
        self._activity = ActivityTracker(on_activity_change)
        self._store = store
        self._history = ContextHistory(prompt, store.load_context())
        self._toolbox = Toolbox(id, tools, external_tools)
        self._inbox: Queue[ChatElement | TriggerEvent] = Queue()
        self._stopped = Event()
        self._message_broker.subscribe(self.id, self.add_message_to_queue)

    @property
    def current_action(self) -> Action | None:
        return self._activity.current_action

    @property
    def is_handling_message(self) -> bool:
        return self._activity.is_handling_message

    @property
    def is_busy(self) -> bool:
        return self._activity.is_busy

    @property
    def seconds_idle(self) -> float | None:
        return self._activity.seconds_idle

    @property
    def has_history(self) -> bool:
        return not self._history.is_empty

    def run(self) -> None:
        while True:
            try:
                messages = [self._inbox.get(), *self._drain_inbox()]
            except ShutDown:
                break

            self._activity.set_busy(True)
            try:
                self._run_turn(messages)
            except Exception as e:
                logger.error(f'A turn of agent "{self.id}" failed.', exc_info=e)
            self._activity.set_busy(False)

        self._toolbox.close()

    def stop(self) -> None:
        self._stopped.set()
        self._message_broker.unsubscribe(self.id)
        self._inbox.shutdown(immediate=True)

    def add_event_to_queue(self, event: TriggerEvent) -> None:
        self._inbox.put(event)

    def add_message_to_queue(self, message: ChatElement) -> None:
        self._inbox.put(message)

    def _drain_inbox(self) -> list[ChatElement | TriggerEvent]:
        messages = []
        try:
            while True:
                messages.append(self._inbox.get_nowait())
        except (Empty, ShutDown):
            return messages

    def _run_turn(self, messages: list[ChatElement | TriggerEvent]) -> None:
        self._history.start_turn()
        self._add_new_messages(messages)
        self._toolbox.refresh()

        while not self._stopped.is_set():
            self._activity.set_action("thinking")
            try:
                completion = self._complete()
            except Exception as e:
                logger.error(f'Agent "{self.id}" could not get a response from the language model.', exc_info=e)
                break

            if self._stopped.is_set():
                break

            response = completion.message
            self._history.append(response)
            self._history.context_tokens = completion.context_tokens

            if not response.tool_calls:
                self._save_context()
                self._deliver_final_response(response.content)
                break

            self._handle_tool_calls(response.tool_calls)
            self._add_new_messages(self._drain_inbox())

    def _complete(self) -> Completion:
        self._compressor.compress_if_needed(self._history, self.id)
        try:
            return self._language_model.complete(self._history.to_request(), self._toolbox.schemas())
        except ContextWindowExceededError:
            logger.warning(f'The context of agent "{self.id}" exceeds the context window of the model.')
            self._compressor.compress(self._history, self.id)
            return self._language_model.complete(self._history.to_request(), self._toolbox.schemas())

    def _add_new_messages(self, messages: list[ChatElement | TriggerEvent]) -> None:
        for message in messages:
            if isinstance(message, Heartbeat | Restart):
                self._history.append(
                    UserMessage(content=ContextRenderer.render_user_message(message)),
                    Expiry(group=message.type, keep=1, shortened=ContextRenderer.render_shortened_event(message)),
                )
                continue

            if not isinstance(message, TriggerEvent):
                self._activity.set_handling_message()

            self._history.append(UserMessage(content=ContextRenderer.render_user_message(message)))

        self._save_context()
        for message in messages:
            self._send_read_receipt(message)

    def _save_context(self) -> None:
        self._store.save_context(self._history.snapshot())

    def _send_read_receipt(self, message: ChatElement | TriggerEvent) -> None:
        if not isinstance(message, Message) or message.sender_id != self._user_id:
            return

        self._message_broker.publish_chat_element(
            ReadReceipt(sender_id=self.id, recipient_id=message.sender_id, message_id=message.id)
        )

    def _deliver_final_response(self, content: str | None) -> None:
        if not content or content.strip() == "NO_REPLY":
            return

        self._message_broker.publish_chat_element(
            Message(sender_id=self.id, recipient_id=self._default_recipient, content=content)
        )

    def _handle_tool_calls(
        self, tool_calls: list[ChatCompletionMessageToolCall | ChatCompletionMessageCustomToolCall]
    ) -> None:
        for call in tool_calls:
            if self._stopped.is_set():
                return

            if not isinstance(call, ChatCompletionMessageToolCall):
                continue

            tool = self._toolbox.find(call.function.name)
            if tool is None:
                content = json.dumps({"error": f"Unknown tool: {call.function.name}"})
            else:
                self._activity.set_action(ToolActionMapper.map(tool.name))
                content = self._toolbox.run(tool, call.function.arguments)
                self._activity.set_action("thinking")
            self._history.append(ToolResult(content=content, tool_call_id=call.id))
