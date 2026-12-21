from pydantic import BaseModel

from shared_models.mcp import ToolPermission


class ToolPermissions(BaseModel):
    servers: dict[str, dict[str, ToolPermission]] = {}
