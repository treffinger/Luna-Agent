from urllib.parse import quote, urlparse

from authlib.integrations.requests_client import OAuth2Session, OAuthError
from mcp.shared.auth import OAuthToken

from models.external_mcp import McpCredentials

INVALID_LOGIN_ERRORS = ("invalid_grant", "invalid_client", "unauthorized_client")
TIMEOUT_SECONDS = 30


def refresh_tokens(credentials: McpCredentials) -> OAuthToken | None:
    client_info = credentials.client_info
    method = client_info.token_endpoint_auth_method or "none"
    client_id, client_secret = client_info.client_id, client_info.client_secret
    if method == "client_secret_basic" and client_secret:
        client_id, client_secret = quote(client_id, safe=""), quote(client_secret, safe="")

    resource = _resource(credentials)
    parameters = {"resource": resource} if resource else {}

    with OAuth2Session(  # pyright: ignore[reportGeneralTypeIssues]
        client_id=client_id,
        client_secret=client_secret,
        token_endpoint_auth_method=method,
        default_timeout=TIMEOUT_SECONDS,
    ) as session:
        try:
            token = session.refresh_token(
                _token_endpoint(credentials), refresh_token=credentials.tokens.refresh_token, **parameters
            )
        except OAuthError as e:
            if e.error in INVALID_LOGIN_ERRORS:
                return None
            raise
    return OAuthToken.model_validate({"scope": credentials.tokens.scope, **token})


def _token_endpoint(credentials: McpCredentials) -> str:
    metadata = credentials.oauth_metadata
    if metadata and metadata.token_endpoint:
        return str(metadata.token_endpoint)
    server = urlparse(credentials.server_url)
    return f"{server.scheme}://{server.netloc}/token"


def _resource(credentials: McpCredentials) -> str | None:
    metadata = credentials.protected_resource_metadata
    return str(metadata.resource) if metadata else None
