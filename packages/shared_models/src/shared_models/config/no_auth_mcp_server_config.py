from typing import Literal

from .mcp_server_config import McpServerConfig


class NoAuthMcpServerConfig(McpServerConfig):
    auth: Literal["none"]
