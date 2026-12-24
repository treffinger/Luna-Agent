from collections import deque
from collections.abc import Callable
from functools import partial

from pydantic import BaseModel

from models import ContentPart, ImageContent, SystemMessage, TextContent, ToolResult, UserMessage
from models.history import Expiry

MAX_IMAGES = 5
IMAGE_GROUP = "image"


class ContextHistory:
    def __init__(self, prompt: str) -> None:
        self._messages: list[BaseModel] = [SystemMessage(content=prompt)]
        self._expiring: dict[str, deque[tuple[BaseModel, Callable[[], None]]]] = {}
        self._turn_start = 0
        self.context_tokens = 0

    def start_turn(self) -> None:
        self._turn_start = len(self._messages)

    def append(self, message: BaseModel, expiry: Expiry | None = None) -> None:
        if expiry:
            self._track_expiry(message, expiry)
        self._messages.append(message)
        if isinstance(message, ToolResult):
            self._track_images(message)

    def to_request(self) -> list[dict]:
        messages = []
        for i, message in enumerate(self._messages):
            data = message.model_dump()
            if i < self._turn_start or data.get("reasoning_content") is None:
                data.pop("reasoning_content", None)
            messages.append(data)
        return messages

    def split_open_messages(self) -> tuple[list[BaseModel], list[BaseModel]]:
        end = len(self._messages)
        while end > 1 and isinstance(self._messages[end - 1], UserMessage):
            end -= 1
        return self._messages[1:end], self._messages[end:]

    def replace_with_summary(self, summary: UserMessage) -> None:
        _, open_messages = self.split_open_messages()
        self._messages = [self._messages[0], summary, *open_messages]
        self._forget_removed_messages()
        self._turn_start = len(self._messages)
        self.context_tokens = 0

    def _track_expiry(self, message: BaseModel, expiry: Expiry) -> None:
        if not isinstance(message, UserMessage | ToolResult):
            raise TypeError(f'A message of type "{type(message).__name__}" cannot expire.')

        self._track(expiry.group, expiry.keep, message, partial(self._shorten, message, expiry.shortened))

    def _track_images(self, result: ToolResult) -> None:
        if isinstance(result.content, str):
            return

        for i, part in enumerate(result.content):
            if isinstance(part, ImageContent):
                self._track(IMAGE_GROUP, MAX_IMAGES, result, partial(self._remove_image, result.content, i))

    def _track(self, group: str, keep: int, message: BaseModel, expire: Callable[[], None]) -> None:
        entries = self._expiring.setdefault(group, deque())
        entries.append((message, expire))
        while len(entries) > keep:
            _, expire_oldest = entries.popleft()
            expire_oldest()

    def _forget_removed_messages(self) -> None:
        remaining = {id(message) for message in self._messages}
        for group, entries in self._expiring.items():
            self._expiring[group] = deque(entry for entry in entries if id(entry[0]) in remaining)

    def _shorten(self, message: UserMessage | ToolResult, shortened: str) -> None:
        message.content = shortened

    def _remove_image(self, parts: list[ContentPart], index: int) -> None:
        parts[index] = TextContent(text="[Older image removed from context]")
