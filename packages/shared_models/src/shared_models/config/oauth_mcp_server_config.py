from typing import Annotated, Literal, Self

from pydantic import Field, SecretStr, model_validator

from .mcp_server_config import McpServerConfig

type Scope = Annotated[str, Field(pattern=r"^\S+$")]


class OAuthMcpServerConfig(McpServerConfig):
    auth: Literal["oauth"]
    client_id: str | None = Field(default=None, min_length=1, alias="client-id")
    client_secret: SecretStr | None = Field(default=None, min_length=1, alias="client-secret")
    scopes: tuple[Scope, ...] = ()

    @model_validator(mode="after")
    def _check_client(self) -> Self:
        if self.client_secret and not self.client_id:
            raise ValueError("'client-secret' requires 'client-id'.")
        return self
