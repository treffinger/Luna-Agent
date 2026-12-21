from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

from .bearer_mcp_server_config import BearerMcpServerConfig
from .config_types import HttpUrlString
from .no_auth_mcp_server_config import NoAuthMcpServerConfig
from .oauth_mcp_server_config import OAuthMcpServerConfig

type ReasoningEffort = Literal["minimal", "low", "medium", "high", "xhigh", "max"]
type AnyMcpServerConfig = Annotated[
    NoAuthMcpServerConfig | BearerMcpServerConfig | OAuthMcpServerConfig, Field(discriminator="auth")
]


class AgentConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    model: str = Field(min_length=1)
    llm_api_key: SecretStr = Field(alias="llm-api-key")
    endpoint: HttpUrlString | None = None
    reasoning_effort: ReasoningEffort = Field(alias="reasoning-effort")
    compression_threshold: int = Field(default=100_000, ge=50_000, alias="compression-threshold")
    mcp_servers: tuple[AnyMcpServerConfig, ...] = Field(default=(), alias="mcp-servers")

    @field_validator("mcp_servers")
    @classmethod
    def _check_unique_names(cls, value: tuple[AnyMcpServerConfig, ...]) -> tuple[AnyMcpServerConfig, ...]:
        if len({server.name.lower() for server in value}) != len(value):
            raise ValueError("Every MCP server needs its own 'name'.")
        return value
