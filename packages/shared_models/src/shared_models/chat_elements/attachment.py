from pydantic import BaseModel


class Attachment(BaseModel):
    id: str
    name: str
