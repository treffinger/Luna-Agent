import json
from typing import Any, override
from urllib.parse import urlparse

import httpx2

PROTECTED_RESOURCE_METADATA_PATH = "/.well-known/oauth-protected-resource"


class RootIssuerTransport(httpx2.AsyncBaseTransport):
    def __init__(self, inner: httpx2.AsyncBaseTransport) -> None:
        self._inner = inner

    @override
    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        response = await self._inner.handle_async_request(request)
        if response.status_code != 200 or not request.url.path.startswith(PROTECTED_RESOURCE_METADATA_PATH):
            return response

        content = await response.aread()
        try:
            metadata = json.loads(content)
        except ValueError:
            return httpx2.Response(response.status_code, content=content, request=request)

        servers = metadata.get("authorization_servers") if isinstance(metadata, dict) else None
        if isinstance(servers, list):
            metadata["authorization_servers"] = [self._without_root_slash(server) for server in servers]
        return httpx2.Response(response.status_code, json=metadata, request=request)

    @override
    async def aclose(self) -> None:
        await self._inner.aclose()

    @staticmethod
    def _without_root_slash(server: Any) -> Any:
        if not isinstance(server, str):
            return server
        url = urlparse(server)
        if url.path == "/" and not url.params and not url.query and not url.fragment:
            return server.removesuffix("/")
        return server
