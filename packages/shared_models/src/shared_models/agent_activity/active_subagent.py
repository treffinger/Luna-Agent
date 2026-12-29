from pydantic import BaseModel

from .action import Action
from .agent_view import AgentView


class ActiveSubagent(BaseModel):
    agent_id: str
    user_facing_title: str
    busy: bool
    action: Action | None = None
    views: list[AgentView] = []
