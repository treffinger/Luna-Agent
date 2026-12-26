from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import TYPE_CHECKING, override

from croniter import CroniterBadDateError, croniter
from pydantic import BaseModel, Field

from clock import Clock

from .tool import Tool

if TYPE_CHECKING:
    from supervisor import Supervisor


class InvokeSubagentArgs(BaseModel):
    description: str = Field(
        description="Description of what the agent does. This information is recorded for you in case the context of this conversation is compressed"
    )
    user_facing_title: str = Field(
        min_length=1,
        description="Human-readable description of the subagent in a few words, e.g. 'Compare flights to Lisbon'. The user sees it in the interface, so write it in the user's language and avoid technical terms such as agent, cron or hook. Leave out the time and schedule, because the interface already shows them based on the hook",
    )
    prompt: str = Field(description="The task of the subagent. It becomes part of its system prompt")
    cron_hook: str | None = Field(
        default=None,
        description="Cron expression with 5 fields (minute hour day-of-month month day-of-week). If set, the agent is invoked automatically on this schedule instead of immediately",
    )
    time_hook: str | None = Field(
        default=None,
        description="ISO 8601 date and time in the future, e.g. '2026-12-20T15:10'. If set, the agent is invoked once at this time instead of immediately",
    )


class InvokeSubagent(Tool[InvokeSubagentArgs]):
    def __init__(self, supervisor: Supervisor) -> None:
        super().__init__(
            "invoke_subagent",
            "Create a new agent with the given prompt. It can have only one hook: set cron_hook or time_hook, not both",
            InvokeSubagentArgs,
        )
        self._supervisor = supervisor

    @override
    def _main(self, args: InvokeSubagentArgs) -> str:
        cron = args.cron_hook
        time = args.time_hook

        if cron and not self._is_valid_cron(cron):
            return json.dumps({"error": "Invalid cron expression. Use 5 fields, e.g. '0 9 * * 1-5'."})

        if cron and time:
            return json.dumps({"error": "Set either cron_hook or time_hook, not both."})

        if time and not self._is_future_time(time):
            return json.dumps(
                {"error": "Invalid time. Use an ISO 8601 date and time in the future, e.g. '2026-12-20T15:10'."}
            )

        agent_id = self._supervisor.invoke_subagent(args.prompt, args.description, args.user_facing_title, cron, time)
        return json.dumps({"status": "The subagent has been successfully created.", "agent_id": agent_id})

    def _is_valid_cron(self, cron: str) -> bool:
        if len(cron.split()) != 5 or not croniter.is_valid(cron):
            return False

        try:
            croniter(cron).get_next()
        except CroniterBadDateError:
            return False
        return True

    def _is_future_time(self, time: str) -> bool:
        try:
            target = Clock.parse(time)
        except ValueError:
            return False
        return target > datetime.now(UTC)
