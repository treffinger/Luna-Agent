from __future__ import annotations

import json
from typing import TYPE_CHECKING, override

from pydantic import BaseModel, Field

from .tool import Tool

if TYPE_CHECKING:
    from voice.call_manager import CallManager


class StartCallArgs(BaseModel):
    phone_number: str = Field(description="Number to call in international format, e.g. +4930123456")
    task: str = Field(
        description="The one thing to achieve on the phone, with everything needed for it: who is called, on whose behalf, facts, constraints and the expected answer. The voice agent knows nothing else"
    )


PHONE_NOT_SET_UP_ERROR = (
    "The call was not started: the phone feature has not been set up yet. Do not try again. "
    "Tell the user that they have to set it up before calls can be made. "
    "If you are a sub-agent, report this to the orchestrator so that it tells the user."
)


class StartCall(Tool[StartCallArgs]):
    def __init__(self, call_manager: CallManager | None, requester_id: str) -> None:
        self._call_manager = call_manager
        self._requester_id = requester_id
        super().__init__(
            "start_call",
            "Start an outgoing phone call. A separate voice agent talks to the person and pursues the task. The result arrives later as a message",
            StartCallArgs,
        )

    @override
    def _main(self, args: StartCallArgs) -> str:
        if not self._call_manager:
            return json.dumps({"error": PHONE_NOT_SET_UP_ERROR})

        try:
            call_id = self._call_manager.start_call(args.phone_number, args.task, self._requester_id)
        except ValueError as e:
            return json.dumps({"error": str(e)})

        return json.dumps(
            {
                "status": "The call has been started. Do not wait for it: end your turn, with NO_REPLY if there is nothing else to report. The result will arrive as a message.",
                "call_id": call_id,
            }
        )
