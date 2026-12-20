import json
from typing import Callable, override

from pydantic import BaseModel, Field

from tools.tool import Tool


class SendDtmfArgs(BaseModel):
    digits: str = Field(pattern=r"^[0-9*#]{1,32}$", description="Keys to press, e.g. '1' or '4711#'")


class SendDtmf(Tool[SendDtmfArgs]):
    def __init__(self, send: Callable[[str], None]) -> None:
        self._send = send
        super().__init__("send_dtmf", "Press keys on the phone, for example in a phone menu", SendDtmfArgs)

    @override
    def _main(self, args: SendDtmfArgs) -> str:
        self._send(args.digits)
        return json.dumps({"status": f"Keys {args.digits} pressed."})
