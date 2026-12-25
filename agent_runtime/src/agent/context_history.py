from collections import deque
from collections.abc import Callable
from functools import partial

from models import AgentMessage, ContentPart, ImageContent, SystemMessage, TextContent, ToolResult, UserMessage
from models.history import AgentContext, Expiry, HistoryEntry, HistoryMessage

MAX_IMAGES = 5
IMAGE_GROUP = "image"


class ContextHistory:
    def __init__(self, prompt: str, context: AgentContext) -> None:
        self._system_message = SystemMessage(content=prompt)
        self._entries: list[HistoryEntry] = []
        self._expiring: dict[str, deque[tuple[HistoryMessage, Callable[[], None]]]] = {}
        self._load_history(context.entries)
        self._turn_start = len(self._entries)
        self.context_tokens = context.context_tokens

    @property
    def is_empty(self) -> bool:
        return not self._entries

    def snapshot(self) -> AgentContext:
        entries = [
            HistoryEntry(message=self._reduce_for_storage(entry.message), expiry=entry.expiry)
            for entry in self._entries
        ]
        return AgentContext(entries=entries, context_tokens=self.context_tokens)

    def start_turn(self) -> None:
        self._turn_start = len(self._entries)

    def append(self, message: HistoryMessage, expiry: Expiry | None = None) -> None:
        if expiry:
            self._track_expiry(message, expiry)
        self._entries.append(HistoryEntry(message=message, expiry=expiry))
        if isinstance(message, ToolResult):
            self._track_images(message)

    def to_request(self) -> list[dict]:
        messages = [self._system_message.model_dump()]
        for i, entry in enumerate(self._entries):
            data = entry.message.model_dump()
            if i < self._turn_start or data.get("reasoning_content") is None:
                data.pop("reasoning_content", None)
            messages.append(data)
        return messages

    def split_open_messages(self) -> tuple[list[HistoryMessage], list[HistoryMessage]]:
        end = self._open_messages_start()
        messages = [entry.message for entry in self._entries]
        return messages[:end], messages[end:]

    def replace_with_summary(self, summary: UserMessage) -> None:
        self._entries = [HistoryEntry(message=summary), *self._entries[self._open_messages_start() :]]
        self._forget_removed_messages()
        self._turn_start = len(self._entries)
        self.context_tokens = 0

    def _reduce_for_storage(self, message: HistoryMessage) -> HistoryMessage:
        if isinstance(message, AgentMessage):
            return message.model_copy(update={"reasoning_content": None})

        if isinstance(message, ToolResult) and not isinstance(message.content, str):
            parts = [
                (
                    TextContent(text="[Image removed from context by restart]")
                    if isinstance(part, ImageContent)
                    else part
                )
                for part in message.content
            ]
            return message.model_copy(update={"content": parts})
        return message

    def _open_messages_start(self) -> int:
        start = len(self._entries)
        while start > 0 and isinstance(self._entries[start - 1].message, UserMessage):
            start -= 1
        return start

    def _track_expiry(self, message: HistoryMessage, expiry: Expiry) -> None:
        if not isinstance(message, UserMessage | ToolResult):
            raise TypeError(f'A message of type "{type(message).__name__}" cannot expire.')

        self._track(expiry.group, expiry.keep, message, partial(self._shorten, message, expiry.shortened))

    def _track_images(self, result: ToolResult) -> None:
        if isinstance(result.content, str):
            return

        for i, part in enumerate(result.content):
            if isinstance(part, ImageContent):
                self._track(IMAGE_GROUP, MAX_IMAGES, result, partial(self._remove_image, result.content, i))

    def _track(self, group: str, keep: int, message: HistoryMessage, expire: Callable[[], None]) -> None:
        entries = self._expiring.setdefault(group, deque())
        entries.append((message, expire))
        while len(entries) > keep:
            _, expire_oldest = entries.popleft()
            expire_oldest()

    def _forget_removed_messages(self) -> None:
        remaining = {id(entry.message) for entry in self._entries}
        for group, entries in self._expiring.items():
            self._expiring[group] = deque(entry for entry in entries if id(entry[0]) in remaining)

    def _shorten(self, message: UserMessage | ToolResult, shortened: str) -> None:
        message.content = shortened

    def _remove_image(self, parts: list[ContentPart], index: int) -> None:
        parts[index] = TextContent(text="[Older image removed from context]")

    def _load_history(self, entries: list[HistoryEntry]) -> None:
        for entry in entries:
            self.append(entry.message, entry.expiry)
