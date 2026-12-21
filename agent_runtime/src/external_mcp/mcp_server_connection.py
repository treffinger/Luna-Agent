import time
from collections.abc import Callable

import httpx2

from logger import logger
from mcp_connection import McpSession
from models.external_mcp import McpToolInfo
from shared_models.config import AnyMcpServerConfig
from shared_models.mcp import McpServerState, McpStatus
from tools.mcp_tool import McpTool

from .error_description import describe_error

RETRY_SECONDS = 60


class McpServerConnection:
    def __init__(self, server: AnyMcpServerConfig, on_change: Callable[[], None]) -> None:
        self._server = server
        self._on_change = on_change
        self._generation = 0
        self._error: str | None = None
        self._failed_at: float | None = None
        self._known_tools: list[McpToolInfo] = []

    @property
    def name(self) -> str:
        return self._server.name

    @property
    def known_tools(self) -> list[McpToolInfo]:
        return self._known_tools

    @property
    def generation(self) -> int:
        return self._generation

    @property
    def requires_login(self) -> bool:
        return False

    def load_tools(self) -> tuple[McpSession, list[McpTool]] | None:
        if self.requires_login:
            return None
        if self._failed_at is not None and time.monotonic() - self._failed_at < RETRY_SECONDS:
            return None

        session = McpSession(self._server.url, self._create_auth())
        try:
            tools = McpTool.load(session)
        except Exception as e:
            session.close()
            self._report_failure(e)
            return None
        self._known_tools = [
            McpToolInfo(name=tool.name, description=tool.schema["function"].get("description") or "") for tool in tools
        ]
        self._report_success()
        return session, tools

    def state(self) -> McpServerState:
        return McpServerState(name=self.name, auth=self._server.auth, status=self._status(), error=self._error)

    def _status(self) -> McpStatus:
        if self.requires_login:
            return "login_required"
        return "connected" if self._failed_at is None else "unavailable"

    def _create_auth(self) -> httpx2.Auth | None:
        return None

    def _describe_failure(self, error: Exception) -> str:
        return describe_error(error)

    def _report_failure(self, error: Exception) -> None:
        description = self._describe_failure(error)
        logger.warning(f'Could not load the tools of the MCP server "{self.name}": {description}')
        self._failed_at = time.monotonic()
        if not self.requires_login:
            self._error = description
        self._on_change()

    def _report_success(self) -> None:
        changed = self._failed_at is not None or self._error is not None
        self._failed_at = None
        self._error = None
        if changed:
            self._on_change()
