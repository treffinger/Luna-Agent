from typing import Literal

from pydantic import BaseModel

from .active_subagent import ActiveSubagent


class SubagentActivity(BaseModel):
    type: Literal["activity"] = "activity"
    subagents: list[ActiveSubagent]
