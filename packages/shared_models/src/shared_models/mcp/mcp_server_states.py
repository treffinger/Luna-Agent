from typing import Literal

from pydantic import BaseModel

from .mcp_server_state import McpServerState


class McpServerStates(BaseModel):
    type: Literal["mcp_servers"] = "mcp_servers"
    servers: list[McpServerState]
