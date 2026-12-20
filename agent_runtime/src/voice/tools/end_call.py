import json
from typing import Callable, override

from tools.tool import Tool
from voice.call_outcome import CallOutcome


class EndCall(Tool[CallOutcome]):
    def __init__(self, on_end: Callable[[CallOutcome], None]) -> None:
        self._on_end = on_end
        super().__init__("end_call", "Hang up the phone and report the result of the call", CallOutcome)

    @override
    def _main(self, args: CallOutcome) -> str:
        self._on_end(args)
        return json.dumps({"status": "The call is being ended."})
