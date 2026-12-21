from collections.abc import Callable
from threading import Thread

from shared_models.config import AnyMcpServerConfig, BearerMcpServerConfig, OAuthMcpServerConfig
from shared_models.mcp import McpLoginCallback, McpServerState, McpToolState, ToolPermission

from .agent_mcp_tools import AgentMcpTools
from .bearer_mcp_server_connection import BearerMcpServerConnection
from .mcp_server_connection import McpServerConnection
from .mcp_token_store import McpTokenStore
from .oauth_mcp_server_connection import OAuthMcpServerConnection
from .tool_permission_store import ToolPermissionStore


class McpServerRegistry:
    def __init__(
        self,
        servers: tuple[AnyMcpServerConfig, ...],
        token_store: McpTokenStore,
        permissions: ToolPermissionStore,
        on_change: Callable[[], None],
    ) -> None:
        self._connections = {server.name: self._create_connection(server, token_store, on_change) for server in servers}
        self._permissions = permissions

    def start(self) -> None:
        for connection in self._connections.values():
            Thread(target=self._check, args=(connection,), daemon=True).start()

    def create_agent_tools(self) -> AgentMcpTools:
        return AgentMcpTools(list(self._connections.values()), self._permissions)

    def states(self) -> list[McpServerState]:
        return [connection.state() for connection in self._connections.values()]

    def tools(self, name: str) -> list[McpToolState] | None:
        connection = self._connections.get(name)
        if connection is None:
            return None

        self._check(connection)
        return [
            McpToolState(
                name=tool.name,
                description=tool.description,
                permission=self._permissions.permission(name, tool.name),
            )
            for tool in connection.known_tools
        ]

    def set_tool_permission(self, name: str, tool: str, permission: ToolPermission) -> bool:
        connection = self._connections.get(name)
        if connection is None or all(known.name != tool for known in connection.known_tools):
            return False
        self._permissions.set(name, tool, permission)
        return True

    def start_login(self, name: str, redirect_uri: str) -> bool:
        connection = self._oauth_connection(name)
        if connection is None:
            return False
        connection.start_login(redirect_uri)
        return True

    def logout(self, name: str) -> bool:
        connection = self._oauth_connection(name)
        if connection is None:
            return False
        connection.logout()
        return True

    def complete_login(self, callback: McpLoginCallback) -> bool:
        return any(
            isinstance(connection, OAuthMcpServerConnection) and connection.complete_login(callback)
            for connection in self._connections.values()
        )

    def _oauth_connection(self, name: str) -> OAuthMcpServerConnection | None:
        connection = self._connections.get(name)
        return connection if isinstance(connection, OAuthMcpServerConnection) else None

    def _check(self, connection: McpServerConnection) -> None:
        loaded = connection.load_tools()
        if loaded:
            loaded[0].close()

    def _create_connection(
        self, server: AnyMcpServerConfig, token_store: McpTokenStore, on_change: Callable[[], None]
    ) -> McpServerConnection:
        if isinstance(server, OAuthMcpServerConfig):
            return OAuthMcpServerConnection(server, token_store, on_change)
        if isinstance(server, BearerMcpServerConfig):
            return BearerMcpServerConnection(server, on_change)
        return McpServerConnection(server, on_change)
