from typing import Literal

from pydantic import BaseModel


class McpLoginRequest(BaseModel):
    type: Literal["mcp_login"] = "mcp_login"
    server: str
    redirect_uri: str
