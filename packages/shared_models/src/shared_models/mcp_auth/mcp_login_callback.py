from typing import Literal

from pydantic import BaseModel


class McpLoginCallback(BaseModel):
    type: Literal["mcp_login_callback"] = "mcp_login_callback"
    state: str
    code: str | None = None
    iss: str | None = None
    error: str | None = None
