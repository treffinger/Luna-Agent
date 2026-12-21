from pydantic import BaseModel


class McpLoginCallback(BaseModel):
    state: str
    code: str | None = None
    iss: str | None = None
    error: str | None = None
