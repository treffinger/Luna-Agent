from pydantic import BaseModel

from models import ImageContent, SystemMessage, TextContent, ToolResult, UserMessage

MAX_IMAGES = 5


class ContextHistory:
    def __init__(self, prompt: str) -> None:
        self._messages: list[BaseModel] = [SystemMessage(content=prompt)]
        self._turn_start = 0
        self.context_tokens = 0

    def start_turn(self) -> None:
        self._turn_start = len(self._messages)

    def append(self, message: BaseModel) -> None:
        self._messages.append(message)
        if isinstance(message, ToolResult):
            self._prune_images()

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
        self._turn_start = len(self._messages)
        self.context_tokens = 0

    def _prune_images(self) -> None:
        remaining = MAX_IMAGES
        for message in reversed(self._messages):
            if not isinstance(message, ToolResult) or isinstance(message.content, str):
                continue

            for i in reversed(range(len(message.content))):
                if not isinstance(message.content[i], ImageContent):
                    continue

                if remaining:
                    remaining -= 1
                else:
                    message.content[i] = TextContent(text="[Older image removed from context]")
