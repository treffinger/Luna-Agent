from pydantic import BaseModel


class SubagentSummary(BaseModel):
    agent_id: str
    description: str
    cron: str | None = None
    time: str | None = None
