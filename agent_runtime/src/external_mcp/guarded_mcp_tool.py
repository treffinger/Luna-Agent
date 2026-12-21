import json
from typing import override

from models import ContentPart
from tools import BaseTool
from tools.mcp_tool import McpTool

from .tool_permission_store import ToolPermissionStore

FORBIDDEN_NOTICE = "[Forbidden by the user: calls are rejected] "
FORBIDDEN_ERROR = "The user has forbidden this tool. Tell the user if you need it."


class GuardedMcpTool(BaseTool):
    def __init__(self, tool: McpTool, server: str, permissions: ToolPermissionStore) -> None:
        self.name = tool.name
        self._tool = tool
        self._server = server
        self._permissions = permissions

    @property
    @override
    def schema(self) -> dict:
        schema = self._tool.schema
        if not self._is_forbidden():
            return schema

        function = schema["function"]
        description = f"{FORBIDDEN_NOTICE}{function.get('description', '')}"
        return {**schema, "function": {**function, "description": description}}

    @override
    def run(self, raw_args: str) -> str | list[ContentPart]:
        if self._is_forbidden():
            return json.dumps({"error": FORBIDDEN_ERROR})
        return self._tool.run(raw_args)

    @override
    def close(self) -> None:
        self._tool.close()

    def _is_forbidden(self) -> bool:
        return self._permissions.permission(self._server, self.name) == "forbidden"
