from pydantic import BaseModel


class ActiveSubagent(BaseModel):
    agent_id: str
    description: str
    busy: bool
