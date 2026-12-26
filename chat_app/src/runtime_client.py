from datetime import date
from urllib.parse import quote
from uuid import UUID

import requests
from pydantic import TypeAdapter

from shared_models.mcp import McpLoginCallback, McpLoginStart, McpToolPermissionChange, McpToolState, ToolPermission
from shared_models.subagents import BrowserFrame, ScheduledSubagents, SubagentCalendar, TerminalState

TIMEOUT_SECONDS = 10
TOOLS_TIMEOUT_SECONDS = 30
TOOL_STATES = TypeAdapter(list[McpToolState])


class RuntimeClient:
    def __init__(self, base_url: str, token: str) -> None:
        self._base_url = base_url
        self._headers = {"Authorization": f"Bearer {token}"}

    def start_mcp_login(self, name: str, redirect_uri: str) -> bool:
        body = McpLoginStart(redirect_uri=redirect_uri)
        return self._request("POST", f"{self._server_path(name)}/login", body.model_dump(mode="json")) is not None

    def logout_mcp(self, name: str) -> bool:
        return self._request("POST", f"{self._server_path(name)}/logout") is not None

    def complete_mcp_login(self, callback: McpLoginCallback) -> bool:
        return self._request("POST", "/mcp/callback", callback.model_dump(mode="json")) is not None

    def get_mcp_tools(self, name: str) -> list[McpToolState] | None:
        response = self._request("GET", f"{self._server_path(name)}/tools", timeout=TOOLS_TIMEOUT_SECONDS)
        return None if response is None else TOOL_STATES.validate_json(response.content)

    def set_mcp_tool_permission(self, name: str, tool: str, permission: ToolPermission) -> bool:
        body = McpToolPermissionChange(permission=permission)
        path = f"{self._server_path(name)}/tools/{quote(tool, safe='')}"
        return self._request("PUT", path, body.model_dump(mode="json")) is not None

    def get_scheduled_subagents(self) -> ScheduledSubagents | None:
        response = self._request("GET", "/subagents/scheduled")
        return None if response is None else ScheduledSubagents.model_validate_json(response.content)

    def get_subagent_calendar(self, first_day: date) -> SubagentCalendar | None:
        response = self._request("GET", "/subagents/calendar", params={"from": first_day.isoformat()})
        return None if response is None else SubagentCalendar.model_validate_json(response.content)

    def get_subagent_terminal(self, agent_id: UUID) -> TerminalState | None:
        response = self._request("GET", f"/subagents/{agent_id}/terminal")
        return None if response is None else TerminalState.model_validate_json(response.content)

    def get_subagent_browser(self, agent_id: UUID, after: int | None) -> BrowserFrame | None:
        response = self._request("GET", f"/subagents/{agent_id}/browser", params={"after": after})
        return None if response is None else BrowserFrame.model_validate_json(response.content)

    def _server_path(self, name: str) -> str:
        return f"/mcp/servers/{quote(name, safe='')}"

    def _request(
        self,
        method: str,
        path: str,
        body: dict | None = None,
        params: dict | None = None,
        timeout: float = TIMEOUT_SECONDS,
    ) -> requests.Response | None:
        response = requests.request(
            method, f"{self._base_url}{path}", json=body, params=params, headers=self._headers, timeout=timeout
        )
        if response.status_code == 404:
            return None
        response.raise_for_status()
        return response
