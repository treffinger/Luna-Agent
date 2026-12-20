from pydantic import BaseModel


class ReadImageRequest(BaseModel):
    path: str
