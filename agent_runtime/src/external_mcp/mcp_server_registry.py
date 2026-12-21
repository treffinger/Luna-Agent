from collections.abc import Callable
from threading import Thread

from logger import logger
from shared_models.config import AnyMcpServerConfig, BearerMcpServerConfig, OAuthMcpServerConfig
from shared_models.mcp_auth import McpAuthRequest, McpLoginCallback, McpLoginRequest, McpLogoutRequest, McpServerState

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

    def handle(self, request: McpAuthRequest) -> None:
        if isinstance(request, McpLoginCallback):
            self._complete_login(request)
            return

        connection = self._connections.get(request.server)
        if not isinstance(connection, OAuthMcpServerConnection):
            logger.warning(f'There is no MCP server with OAuth login called "{request.server}".')
        elif isinstance(request, McpLoginRequest):
            connection.start_login(request.redirect_uri)
        elif isinstance(request, McpLogoutRequest):
            connection.logout()

    def _complete_login(self, callback: McpLoginCallback) -> None:
        for connection in self._connections.values():
            if isinstance(connection, OAuthMcpServerConnection) and connection.complete_login(callback):
                return
        logger.warning("Ignoring a login callback which belongs to no running login.")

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
