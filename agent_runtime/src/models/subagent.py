from pydantic import BaseModel, ConfigDict

from agent import Agent
from hooks.base_hook import BaseHook


class Subagent(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    agent_id: str
    description: str
    agent: Agent
    cron: str | None = None
    time: str | None = None
    hook: BaseHook | None = None
