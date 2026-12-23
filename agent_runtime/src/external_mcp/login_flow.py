import asyncio
import secrets
from collections.abc import Callable
from queue import Empty, Queue
from threading import Thread
from typing import Self
from urllib.parse import parse_qs, urlparse

from mcp import Client
from mcp.client.auth import AuthorizationCodeResult, OAuthClientProvider, OAuthFlowError
from mcp.client.auth.oauth2 import OAuthContext
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.auth import OAuthClientInformationFull, OAuthClientMetadata
from pydantic import AnyUrl

from logger import logger
from mcp_connection import create_http_client
from models.external_mcp import McpCredentials
from shared_models.config import OAuthMcpServerConfig
from shared_models.mcp import McpLoginCallback

from .error_description import describe_error
from .login_adjustments import apply_authorization_params, apply_client_authentication, apply_configured_scopes
from .login_challenge_transport import LoginChallengeTransport
from .memory_token_storage import MemoryTokenStorage
from .root_issuer_transport import RootIssuerTransport

CLIENT_NAME = "Luna"
LOGIN_TIMEOUT_SECONDS = 600
LOOPBACK_HOSTS = ("localhost", "127.0.0.1", "::1")

type LoginDone = Callable[["LoginFlow", McpCredentials | None, str | None], None]


class LoginFlow:
    def __init__(
        self,
        server: OAuthMcpServerConfig,
        redirect_uri: str,
        on_authorization_url: Callable[[], None],
        on_done: LoginDone,
    ) -> None:
        self.authorization_url: str | None = None
        self._server = server
        self._redirect_uri = redirect_uri
        self._on_authorization_url = on_authorization_url
        self._on_done = on_done
        self._state: str | None = None
        self._callbacks: Queue[McpLoginCallback | None] = Queue()

    def start(self) -> Self:
        Thread(target=self._run, daemon=True).start()
        return self

    def matches(self, state: str) -> bool:
        return self._state is not None and secrets.compare_digest(self._state.encode(), state.encode())

    def deliver(self, callback: McpLoginCallback) -> None:
        self._callbacks.put(callback)

    def cancel(self) -> None:
        self._callbacks.put(None)

    def _run(self) -> None:
        try:
            credentials = asyncio.run(self._authorize())
        except Exception as e:
            description = describe_error(e)
            logger.warning(f'The login to the MCP server "{self._server.name}" failed: {description}')
            self._on_done(self, None, description)
            return
        self._on_done(self, credentials, None)

    async def _authorize(self) -> McpCredentials:
        storage = MemoryTokenStorage(self._configured_client())
        provider = OAuthClientProvider(
            self._server.url,
            self._client_metadata(),
            storage,
            lambda url: self._show_authorization_url(provider.context, url),
            self._wait_for_callback,
        )
        try:
            http_transport = RootIssuerTransport(LoginChallengeTransport(self._server.url))
            async with create_http_client(provider, http_transport) as http_client:
                transport = streamable_http_client(self._server.url, http_client=http_client)
                async with Client(transport, mode="legacy") as client:
                    await client.list_tools()
        except Exception:
            if storage.tokens is None:
                raise

        if storage.tokens is None or storage.client_info is None:
            raise OAuthFlowError("The server did not ask for a login.")

        context = provider.context
        return McpCredentials(
            server_url=self._server.url,
            configured_client_id=self._server.client_id,
            client_info=storage.client_info,
            tokens=storage.tokens,
            expires_at=context.token_expiry_time,
            oauth_metadata=context.oauth_metadata,
            protected_resource_metadata=context.protected_resource_metadata,
        )

    def _client_metadata(self) -> OAuthClientMetadata:
        is_loopback = urlparse(self._redirect_uri).hostname in LOOPBACK_HOSTS
        return OAuthClientMetadata(
            client_name=CLIENT_NAME,
            redirect_uris=[AnyUrl(self._redirect_uri)],
            grant_types=["authorization_code", "refresh_token"],
            response_types=["code"],
            application_type="native" if is_loopback else "web",
        )

    def _configured_client(self) -> OAuthClientInformationFull | None:
        if not self._server.client_id:
            return None

        secret = self._server.client_secret
        return OAuthClientInformationFull(
            client_id=self._server.client_id,
            client_secret=secret.get_secret_value() if secret else None,
            redirect_uris=[AnyUrl(self._redirect_uri)],
        )

    async def _show_authorization_url(self, context: OAuthContext, url: str) -> None:
        apply_client_authentication(self._server, context)
        url = apply_configured_scopes(self._server, context, url)
        url = apply_authorization_params(self._server, url)
        self._state = parse_qs(urlparse(url).query)["state"][0]
        self.authorization_url = url
        self._on_authorization_url()

    async def _wait_for_callback(self) -> AuthorizationCodeResult:
        try:
            callback = await asyncio.to_thread(self._callbacks.get, True, LOGIN_TIMEOUT_SECONDS)
        except Empty as e:
            raise OAuthFlowError("The login took too long.") from e

        if callback is None:
            raise OAuthFlowError("The login was cancelled.")
        if callback.error or not callback.code:
            raise OAuthFlowError(f"The authorization server refused the login: {callback.error or 'no code'}")
        return AuthorizationCodeResult(code=callback.code, state=callback.state, iss=callback.iss)
