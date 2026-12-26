from pydantic import BaseModel

from .agent_view import AgentView


class ActiveSubagent(BaseModel):
    agent_id: str
    user_facing_title: str
    busy: bool
    views: list[AgentView] = []
