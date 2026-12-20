from __future__ import annotations

import json
from typing import TYPE_CHECKING, override

from pydantic import BaseModel, Field

from .tool import Tool

if TYPE_CHECKING:
    from supervisor import Supervisor


class DeleteSubagentArgs(BaseModel):
    agent_id: str = Field(description="ID of the subagent that should be deleted")


class DeleteSubagent(Tool[DeleteSubagentArgs]):
    def __init__(self, supervisor: Supervisor) -> None:
        super().__init__(
            "delete_subagent",
            "Delete a subagent for good. It stops working, its hook is removed and its context is lost",
            DeleteSubagentArgs,
        )
        self._supervisor = supervisor

    @override
    def _main(self, args: DeleteSubagentArgs) -> str:
        if not self._supervisor.delete_subagent(args.agent_id):
            return json.dumps({"error": "A subagent with this ID does not exist."})
        return json.dumps({"status": "The subagent has been deleted."})
