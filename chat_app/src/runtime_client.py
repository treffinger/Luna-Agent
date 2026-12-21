from urllib.parse import quote

import requests

from shared_models.mcp import McpLoginCallback, McpLoginStart

TIMEOUT_SECONDS = 10


class RuntimeClient:
    def __init__(self, base_url: str, token: str) -> None:
        self._base_url = base_url
        self._headers = {"Authorization": f"Bearer {token}"}

    def start_mcp_login(self, name: str, redirect_uri: str) -> bool:
        body = McpLoginStart(redirect_uri=redirect_uri)
        return self._post(f"/mcp/servers/{quote(name, safe='')}/login", body.model_dump(mode="json"))

    def logout_mcp(self, name: str) -> bool:
        return self._post(f"/mcp/servers/{quote(name, safe='')}/logout")

    def complete_mcp_login(self, callback: McpLoginCallback) -> bool:
        return self._post("/mcp/callback", callback.model_dump(mode="json"))

    def _post(self, path: str, body: dict | None = None) -> bool:
        response = requests.post(f"{self._base_url}{path}", json=body, headers=self._headers, timeout=TIMEOUT_SECONDS)
        if response.status_code == 404:
            return False
        response.raise_for_status()
        return True
