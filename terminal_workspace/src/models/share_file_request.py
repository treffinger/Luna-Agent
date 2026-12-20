from pydantic import BaseModel


class ShareFileRequest(BaseModel):
    path: str
