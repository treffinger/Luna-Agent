from typing import Literal

from pydantic import BaseModel


class McpLogoutRequest(BaseModel):
    type: Literal["mcp_logout"] = "mcp_logout"
    server: str
