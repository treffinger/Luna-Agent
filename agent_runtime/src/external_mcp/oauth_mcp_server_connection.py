import time
from collections.abc import Callable
from threading import RLock
from typing import override

import httpx2

from models.external_mcp import McpCredentials
from shared_models.config import OAuthMcpServerConfig
from shared_models.mcp_auth import McpLoginCallback, McpServerState, McpStatus

from .access_token_auth import AccessTokenAuth, AccessTokenSource
from .login_flow import LoginFlow
from .login_required_error import LoginRequiredError
from .mcp_server_connection import McpServerConnection
from .mcp_token_store import McpTokenStore
from .token_refresh import refresh_tokens

LOGIN_EXPIRED = "The login is no longer valid."


class OAuthMcpServerConnection(McpServerConnection, AccessTokenSource):
    def __init__(self, server: OAuthMcpServerConfig, store: McpTokenStore, on_change: Callable[[], None]) -> None:
        super().__init__(server, on_change)
        self._oauth_server = server
        self._store = store
        self._lock = RLock()
        self._credentials = store.load(server)
        self._login: LoginFlow | None = None

    @property
    @override
    def requires_login(self) -> bool:
        return self._credentials is None

    @override
    def state(self) -> McpServerState:
        state = super().state()
        login = self._login
        if login:
            state.authorization_url = login.authorization_url
        return state

    @override
    def access_token(self) -> str:
        with self._lock:
            credentials = self._require_credentials()
            if credentials.is_expired():
                credentials = self._refresh(credentials)
            return credentials.tokens.access_token

    @override
    def renew_access_token(self, rejected: str) -> str | None:
        with self._lock:
            credentials = self._require_credentials()
            if credentials.tokens.access_token == rejected:
                credentials = self._refresh(credentials)
            return credentials.tokens.access_token

    @override
    def reject(self, rejected: str) -> None:
        with self._lock:
            if self._credentials and self._credentials.tokens.access_token == rejected:
                self._drop_credentials(LOGIN_EXPIRED)

    def start_login(self, redirect_uri: str) -> None:
        with self._lock:
            if self._login:
                self._login.cancel()
            self._error = None
            self._login = LoginFlow(self._oauth_server, redirect_uri, self._on_change, self._finish_login).start()
        self._on_change()

    def complete_login(self, callback: McpLoginCallback) -> bool:
        login = self._login
        if login is None or not login.matches(callback.state):
            return False
        login.deliver(callback)
        return True

    def logout(self) -> None:
        with self._lock:
            if self._login:
                self._login.cancel()
                self._login = None
            self._drop_credentials(None)

    @override
    def _create_auth(self) -> httpx2.Auth:
        return AccessTokenAuth(self)

    @override
    def _status(self) -> McpStatus:
        if self._login:
            return "authorizing"
        return super()._status()

    def _finish_login(self, login: LoginFlow, credentials: McpCredentials | None, error: str | None) -> None:
        with self._lock:
            if login is not self._login:
                return
            self._login = None
            self._error = error
            if credentials:
                self._store.save(self._oauth_server, credentials)
                self._credentials = credentials
                self._failed_at = None
                self._generation += 1
        self._on_change()

    def _require_credentials(self) -> McpCredentials:
        if self._credentials is None:
            raise LoginRequiredError(self.name)
        return self._credentials

    def _refresh(self, credentials: McpCredentials) -> McpCredentials:
        tokens = refresh_tokens(credentials) if credentials.tokens.refresh_token else None
        if tokens is None:
            self._drop_credentials(LOGIN_EXPIRED)
            raise LoginRequiredError(self.name)

        expires_at = None if tokens.expires_in is None else time.time() + tokens.expires_in
        self._credentials = credentials.model_copy(update={"tokens": tokens, "expires_at": expires_at})
        self._store.save(self._oauth_server, self._credentials)
        return self._credentials

    def _drop_credentials(self, error: str | None) -> None:
        self._credentials = None
        self._failed_at = None
        self._error = error
        self._generation += 1
        self._store.delete(self._oauth_server)
        self._on_change()
