from typing import Annotated, Literal, Self

from pydantic import Field, SecretStr, field_validator, model_validator

from .mcp_server_config import McpServerConfig

type Scope = Annotated[str, Field(pattern=r"^\S+$")]
type AuthorizationParamName = Annotated[str, Field(pattern=r"^\S+$")]

PROTOCOL_PARAMS = frozenset(
    {
        "client_id",
        "code_challenge",
        "code_challenge_method",
        "redirect_uri",
        "resource",
        "response_type",
        "scope",
        "state",
    }
)


class OAuthMcpServerConfig(McpServerConfig):
    auth: Literal["oauth"]
    client_id: str | None = Field(default=None, min_length=1, alias="client-id")
    client_secret: SecretStr | None = Field(default=None, min_length=1, alias="client-secret")
    scopes: tuple[Scope, ...] = ()
    authorization_params: dict[AuthorizationParamName, str] = Field(default_factory=dict, alias="authorization-params")

    @field_validator("authorization_params")
    @classmethod
    def _check_authorization_params(cls, params: dict[str, str]) -> dict[str, str]:
        reserved = PROTOCOL_PARAMS.intersection(params)
        if reserved:
            raise ValueError(f"These parameters are set by the login itself: {', '.join(sorted(reserved))}.")
        return params

    @model_validator(mode="after")
    def _check_client(self) -> Self:
        if self.client_secret and not self.client_id:
            raise ValueError("'client-secret' requires 'client-id'.")
        return self
