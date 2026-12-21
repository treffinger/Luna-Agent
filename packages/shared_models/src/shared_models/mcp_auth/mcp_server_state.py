from typing import Literal

from pydantic import BaseModel

type McpAuthType = Literal["none", "bearer", "oauth"]
type McpStatus = Literal["connected", "login_required", "authorizing", "unavailable"]


class McpServerState(BaseModel):
    name: str
    auth: McpAuthType
    status: McpStatus
    authorization_url: str | None = None
    error: str | None = None
