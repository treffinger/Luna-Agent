from collections.abc import Callable
from threading import Thread

from shared_models.config import AnyMcpServerConfig, BearerMcpServerConfig, OAuthMcpServerConfig
from shared_models.mcp import McpLoginCallback, McpServerState

from .agent_mcp_tools import AgentMcpTools
from .bearer_mcp_server_connection import BearerMcpServerConnection
from .mcp_server_connection import McpServerConnection
from .mcp_token_store import McpTokenStore
from .oauth_mcp_server_connection import OAuthMcpServerConnection


class McpServerRegistry:
    def __init__(
        self, servers: tuple[AnyMcpServerConfig, ...], store: McpTokenStore, on_change: Callable[[], None]
    ) -> None:
        self._connections = {server.name: self._create_connection(server, store, on_change) for server in servers}

    def start(self) -> None:
        for connection in self._connections.values():
            Thread(target=self._check, args=(connection,), daemon=True).start()

    def create_agent_tools(self) -> AgentMcpTools:
        return AgentMcpTools(list(self._connections.values()))

    def states(self) -> list[McpServerState]:
        return [connection.state() for connection in self._connections.values()]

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
        self, server: AnyMcpServerConfig, store: McpTokenStore, on_change: Callable[[], None]
    ) -> McpServerConnection:
        if isinstance(server, OAuthMcpServerConfig):
            return OAuthMcpServerConnection(server, store, on_change)
        if isinstance(server, BearerMcpServerConfig):
            return BearerMcpServerConnection(server, on_change)
        return McpServerConnection(server, on_change)
