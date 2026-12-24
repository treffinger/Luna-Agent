from typing import Literal

from .subagent_summary import SubagentSummary
from .trigger_event import TriggerEvent


class Heartbeat(TriggerEvent[Literal["heartbeat"]]):
    type: Literal["heartbeat"] = "heartbeat"
    instructions: str
    subagents: list[SubagentSummary]
    connected_mcp_servers: list[str]
