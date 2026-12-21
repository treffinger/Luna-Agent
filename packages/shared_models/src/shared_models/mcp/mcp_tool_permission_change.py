from pydantic import BaseModel

from .mcp_tool_state import ToolPermission


class McpToolPermissionChange(BaseModel):
    permission: ToolPermission
