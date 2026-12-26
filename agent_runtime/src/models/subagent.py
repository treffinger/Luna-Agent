from pydantic import ConfigDict, Field

from agent import Agent
from hooks.base_hook import BaseHook
from observation import AgentObserver
from persistence import AgentStore

from .definitions import SubagentDefinition


class Subagent(SubagentDefinition):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    agent: Agent = Field(exclude=True)
    store: AgentStore = Field(exclude=True)
    observer: AgentObserver = Field(exclude=True)
    hook: BaseHook | None = Field(default=None, exclude=True)
