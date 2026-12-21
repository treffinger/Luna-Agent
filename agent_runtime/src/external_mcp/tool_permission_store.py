import os
from pathlib import Path
from threading import Lock

from logger import logger
from models.external_mcp import ToolPermissions
from shared_models.mcp import ToolPermission

PERMISSIONS_PATH = Path("/mnt/mcp-permissions/permissions.json")
DEFAULT_PERMISSION: ToolPermission = "allowed"


class ToolPermissionStore:
    def __init__(self) -> None:
        self._path = PERMISSIONS_PATH
        self._lock = Lock()
        self._permissions = self._read()

    def permission(self, server: str, tool: str) -> ToolPermission:
        with self._lock:
            return self._permissions.servers.get(server, {}).get(tool, DEFAULT_PERMISSION)

    def set(self, server: str, tool: str, permission: ToolPermission) -> None:
        with self._lock:
            servers = {name: dict(tools) for name, tools in self._permissions.servers.items()}
            tools = servers.setdefault(server, {})
            if permission == DEFAULT_PERMISSION:
                tools.pop(tool, None)
            else:
                tools[tool] = permission
            if not tools:
                del servers[server]

            permissions = ToolPermissions(servers=servers)
            self._write(permissions)
            self._permissions = permissions

    def _read(self) -> ToolPermissions:
        try:
            return ToolPermissions.model_validate_json(self._path.read_bytes())
        except FileNotFoundError:
            return ToolPermissions()
        except (OSError, ValueError) as e:
            logger.warning(f"Could not read the MCP tool permissions, so all tools are allowed: {type(e).__name__}")
            return ToolPermissions()

    def _write(self, permissions: ToolPermissions) -> None:
        temporary = self._path.with_suffix(".tmp")
        try:
            temporary.write_text(permissions.model_dump_json())
            os.replace(temporary, self._path)
        except OSError as e:
            logger.error("Could not store the MCP tool permissions.", exc_info=e)
            raise
