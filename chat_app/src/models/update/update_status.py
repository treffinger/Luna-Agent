from pydantic import BaseModel, HttpUrl


class UpdateStatus(BaseModel):
    available: bool
    version: str | None = None
    url: HttpUrl | None = None
