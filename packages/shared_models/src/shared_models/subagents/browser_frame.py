from pydantic import BaseModel


class BrowserFrame(BaseModel):
    url: str
    sequence: int
    image: str | None = None
