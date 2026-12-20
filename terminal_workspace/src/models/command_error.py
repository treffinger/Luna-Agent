from pydantic import BaseModel


class CommandError(BaseModel):
    error: str
    stdout: str
    stderr: str
