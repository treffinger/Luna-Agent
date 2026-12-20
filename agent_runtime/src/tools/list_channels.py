from typing import override

from pydantic import BaseModel

from .tool import Tool


class ListChannelsArgs(BaseModel):
    pass


class ListChannels(Tool[ListChannelsArgs]):
    def __init__(self) -> None:
        super().__init__("list_channels", "Lists all channels", ListChannelsArgs)

    @override
    def _main(self, args: ListChannelsArgs) -> str:
        return ""
