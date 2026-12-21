from mcp_connection import McpSession

from .guarded_mcp_tool import GuardedMcpTool
from .mcp_server_connection import McpServerConnection
from .tool_permission_store import ToolPermissionStore


class AgentMcpTools:
    def __init__(self, connections: list[McpServerConnection], permissions: ToolPermissionStore) -> None:
        self._connections = connections
        self._permissions = permissions
        self._loaded: dict[str, tuple[int, McpSession, list[GuardedMcpTool]]] = {}

    def tools(self) -> list[GuardedMcpTool]:
        return [tool for connection in self._connections for tool in self._tools_of(connection)]

    def close(self) -> None:
        for _, session, _ in self._loaded.values():
            session.close()
        self._loaded.clear()

    def _tools_of(self, connection: McpServerConnection) -> list[GuardedMcpTool]:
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
            session, tools = result
            guarded = [GuardedMcpTool(tool, connection.name, self._permissions) for tool in tools]
            loaded = self._loaded[connection.name] = (generation, session, guarded)
        return loaded[2]
