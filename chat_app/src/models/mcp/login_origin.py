from pydantic import BaseModel, Field


class LoginOrigin(BaseModel):
    origin: str = Field(pattern=r"^https?://[^/\s?#@\\]+$")
