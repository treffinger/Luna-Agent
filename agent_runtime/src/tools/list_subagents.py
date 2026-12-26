from __future__ import annotations

import json
from typing import TYPE_CHECKING, override

from pydantic import BaseModel

from .tool import Tool

if TYPE_CHECKING:
    from supervisor import Supervisor


class ListSubagentsArgs(BaseModel):
    pass


class ListSubagents(Tool[ListSubagentsArgs]):
    def __init__(self, supervisor: Supervisor) -> None:
        super().__init__(
            "list_subagents",
            "List all subagents. cron is set if a subagent is invoked automatically on a schedule, time if it is invoked once at that time",
            ListSubagentsArgs,
        )
        self._supervisor = supervisor

    @override
    def _main(self, args: ListSubagentsArgs) -> str:
        return json.dumps(
            [
                {
                    "agent_id": subagent.agent_id,
                    "user_facing_title": subagent.user_facing_title,
                    "description": subagent.description,
                    "cron": subagent.cron,
                    "time": subagent.time,
                }
                for subagent in self._supervisor.list_subagents()
            ]
        )
