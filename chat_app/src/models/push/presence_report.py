from pydantic import BaseModel, Field


class PresenceReport(BaseModel):
    client_id: str = Field(min_length=1, max_length=64)
    visible: bool
