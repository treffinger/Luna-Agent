from typing import Literal

from pydantic import Field, SecretStr

from .mcp_server_config import McpServerConfig


class BearerMcpServerConfig(McpServerConfig):
    auth: Literal["bearer"]
    token: SecretStr = Field(min_length=1)
