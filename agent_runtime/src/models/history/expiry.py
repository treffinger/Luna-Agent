from pydantic import BaseModel, Field


class Expiry(BaseModel):
    group: str
    keep: int = Field(ge=1)
    shortened: str
