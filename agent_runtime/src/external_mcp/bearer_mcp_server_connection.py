import time
from collections.abc import Callable
from typing import override

import httpx2

from shared_models.config import BearerMcpServerConfig

from .access_token_auth import AccessTokenAuth, AccessTokenSource
from .mcp_server_connection import McpServerConnection

TOKEN_REJECTED = "The server rejected the token."


class BearerMcpServerConnection(McpServerConnection, AccessTokenSource):
    def __init__(self, server: BearerMcpServerConfig, on_change: Callable[[], None]) -> None:
        super().__init__(server, on_change)
        self._token = server.token
        self._rejected = False

    @override
    def access_token(self) -> str:
        return self._token.get_secret_value()

    @override
    def renew_access_token(self, rejected: str) -> str | None:
        return None

    @override
    def reject(self, rejected: str) -> None:
        self._rejected = True
        self._failed_at = time.monotonic()
        self._error = TOKEN_REJECTED
        self._on_change()

    @override
    def _create_auth(self) -> httpx2.Auth:
        return AccessTokenAuth(self)

    @override
    def _describe_failure(self, error: Exception) -> str:
        if self._rejected:
            return TOKEN_REJECTED
        return super()._describe_failure(error)

    @override
    def _report_success(self) -> None:
        self._rejected = False
        super()._report_success()
