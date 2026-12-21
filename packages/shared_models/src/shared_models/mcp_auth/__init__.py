from typing import Annotated

from pydantic import Field

from .mcp_login_callback import McpLoginCallback
from .mcp_login_request import McpLoginRequest
from .mcp_logout_request import McpLogoutRequest
from .mcp_server_state import McpServerState, McpStatus
from .mcp_server_states import McpServerStates

type McpAuthRequest = Annotated[McpLoginRequest | McpLoginCallback | McpLogoutRequest, Field(discriminator="type")]
