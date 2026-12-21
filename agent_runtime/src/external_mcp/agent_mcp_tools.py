from mcp_connection import McpSession
from tools.mcp_tool import McpTool

from .mcp_server_connection import McpServerConnection


class AgentMcpTools:
    def __init__(self, connections: list[McpServerConnection]) -> None:
        self._connections = connections
        self._loaded: dict[str, tuple[int, McpSession, list[McpTool]]] = {}

    def tools(self) -> list[McpTool]:
        return [tool for connection in self._connections for tool in self._tools_of(connection)]

    def close(self) -> None:
        for _, session, _ in self._loaded.values():
            session.close()
        self._loaded.clear()

    def _tools_of(self, connection: McpServerConnection) -> list[McpTool]:
        generation = connection.generation
        loaded = self._loaded.get(connection.name)
        if loaded and loaded[0] != generation:
            loaded[1].close()
            del self._loaded[connection.name]
            loaded = None

        if not loaded:
            result = connection.load_tools()
            if result is None:
                return []
            loaded = self._loaded[connection.name] = (generation, *result)
        return loaded[2]
