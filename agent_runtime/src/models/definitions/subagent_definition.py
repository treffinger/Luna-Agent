from pydantic import BaseModel


class SubagentDefinition(BaseModel):
    agent_id: str
    description: str
    task: str
    cron: str | None = None
    time: str | None = None
