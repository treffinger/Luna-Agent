from __future__ import annotations

import json
from typing import TYPE_CHECKING, override

from croniter import CroniterBadDateError, croniter
from pydantic import BaseModel, Field

from .tool import Tool

if TYPE_CHECKING:
    from supervisor import Supervisor


class InvokeSubagentArgs(BaseModel):
    description: str = Field(
        description="Description of what the agent does. This information is recorded for you in case the context of this conversation is compressed"
    )
    prompt: str = Field(description="The task of the subagent. It becomes part of its system prompt")
    cron_hook: str | None = Field(
        default=None,
        description="Cron expression with 5 fields (minute hour day-of-month month day-of-week), e.g. '0 9 * * 1-5' for weekdays at 09:00. If set, the agent is invoked automatically on this schedule instead of immediately",
    )


class InvokeSubagent(Tool[InvokeSubagentArgs]):
    def __init__(self, supervisor: Supervisor) -> None:
        super().__init__("invoke_subagent", "Create a new agent with the given prompt", InvokeSubagentArgs)
        self._supervisor = supervisor

    @override
    def _main(self, args: InvokeSubagentArgs) -> str:
        cron = args.cron_hook
        if cron and not self._is_valid_cron(cron):
            return json.dumps({"error": "Invalid cron expression. Use 5 fields, e.g. '0 9 * * 1-5'."})

        agent_id = self._supervisor.invoke_subagent(args.prompt, args.description, cron)
        return json.dumps({"status": "The subagent has been successfully created.", "agent_id": agent_id})

    def _is_valid_cron(self, cron: str) -> bool:
        if len(cron.split()) != 5 or not croniter.is_valid(cron):
            return False

        try:
            croniter(cron).get_next()
        except CroniterBadDateError:
            return False
        return True
