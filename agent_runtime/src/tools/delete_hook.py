from __future__ import annotations

import json
from typing import TYPE_CHECKING, override

from pydantic import BaseModel, Field

from .tool import Tool

if TYPE_CHECKING:
    from supervisor import Supervisor


class DeleteHookArgs(BaseModel):
    agent_id: str = Field(description="ID of the subagent whose hook should be deleted")


class DeleteHook(Tool[DeleteHookArgs]):
    def __init__(self, supervisor: Supervisor) -> None:
        super().__init__("delete_hook", "Stop invoking a subagent automatically", DeleteHookArgs)
        self._supervisor = supervisor

    @override
    def _main(self, args: DeleteHookArgs) -> str:
        if not self._supervisor.delete_hook(args.agent_id):
            return json.dumps({"error": "This agent has no hook."})
        return json.dumps({"status": "The hook has been deleted."})
