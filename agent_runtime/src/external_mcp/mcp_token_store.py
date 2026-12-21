import os
from pathlib import Path

from logger import logger
from models.external_mcp import McpCredentials
from shared_models.config import OAuthMcpServerConfig


class McpTokenStore:
    def __init__(self) -> None:
        self._directory = Path("/mnt/mcp-auth")

    def load(self, server: OAuthMcpServerConfig) -> McpCredentials | None:
        try:
            credentials = McpCredentials.model_validate_json(self._path(server).read_bytes())
        except FileNotFoundError:
            return None
        except (OSError, ValueError) as e:
            logger.warning(f'Could not read the login of the MCP server "{server.name}": {type(e).__name__}')
            return None

        if credentials.server_url != server.url or credentials.configured_client_id != server.client_id:
            return None
        if server.client_secret:
            credentials.client_info.client_secret = server.client_secret.get_secret_value()
        return credentials

    def save(self, server: OAuthMcpServerConfig, credentials: McpCredentials) -> None:
        if server.client_secret:
            client_info = credentials.client_info.model_copy(update={"client_secret": None})
            credentials = credentials.model_copy(update={"client_info": client_info})

        path = self._path(server)
        temporary = path.with_suffix(".tmp")
        try:
            with os.fdopen(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as file:
                file.write(credentials.model_dump_json())
            os.replace(temporary, path)
        except OSError as e:
            logger.error(f'Could not store the login of the MCP server "{server.name}".', exc_info=e)

    def delete(self, server: OAuthMcpServerConfig) -> None:
        try:
            self._path(server).unlink(missing_ok=True)
        except OSError as e:
            logger.error(f'Could not delete the login of the MCP server "{server.name}".', exc_info=e)

    def _path(self, server: OAuthMcpServerConfig) -> Path:
        return self._directory / f"{server.name}.json"
