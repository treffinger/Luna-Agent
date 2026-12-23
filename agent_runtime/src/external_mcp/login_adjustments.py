from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from mcp.client.auth.oauth2 import OAuthContext

from shared_models.config import OAuthMcpServerConfig


def apply_configured_scopes(server: OAuthMcpServerConfig, context: OAuthContext, authorization_url: str) -> str:
    if not server.scopes:
        return authorization_url

    scopes = list(server.scopes)
    metadata = context.oauth_metadata
    if metadata and "offline_access" in (metadata.scopes_supported or []) and "offline_access" not in scopes:
        scopes.append("offline_access")
    context.client_metadata.scope = " ".join(scopes)

    url = urlparse(authorization_url)
    query = dict(parse_qsl(url.query))
    query["scope"] = context.client_metadata.scope
    query.pop("prompt", None)
    if "offline_access" in scopes:
        query["prompt"] = "consent"
    return urlunparse(url._replace(query=urlencode(query)))


def apply_authorization_params(server: OAuthMcpServerConfig, authorization_url: str) -> str:
    if not server.authorization_params:
        return authorization_url

    url = urlparse(authorization_url)
    query = dict(parse_qsl(url.query))
    query.update(server.authorization_params)
    return urlunparse(url._replace(query=urlencode(query)))


def apply_client_authentication(server: OAuthMcpServerConfig, context: OAuthContext) -> None:
    client_info = context.client_info
    if not server.client_id or not client_info:
        return

    if not client_info.client_secret:
        client_info.token_endpoint_auth_method = "none"
        return

    metadata = context.oauth_metadata
    supported = metadata.token_endpoint_auth_methods_supported if metadata else None
    use_basic = supported is None or "client_secret_basic" in supported
    client_info.token_endpoint_auth_method = "client_secret_basic" if use_basic else "client_secret_post"
