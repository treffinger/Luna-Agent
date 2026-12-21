import time

from mcp.shared.auth import OAuthClientInformationFull, OAuthMetadata, OAuthToken, ProtectedResourceMetadata
from pydantic import BaseModel

EXPIRY_LEEWAY_SECONDS = 60


class McpCredentials(BaseModel):
    server_url: str
    configured_client_id: str | None = None
    client_info: OAuthClientInformationFull
    tokens: OAuthToken
    expires_at: float | None = None
    oauth_metadata: OAuthMetadata | None = None
    protected_resource_metadata: ProtectedResourceMetadata | None = None

    def is_expired(self) -> bool:
        return self.expires_at is not None and time.time() >= self.expires_at - EXPIRY_LEEWAY_SECONDS
