from typing import override

import httpx2


class LoginChallengeTransport(httpx2.AsyncHTTPTransport):
    def __init__(self, server_url: str) -> None:
        super().__init__()
        self._server_url = httpx2.URL(server_url)

    @override
    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        if request.url == self._server_url and "Authorization" not in request.headers:
            return httpx2.Response(401, request=request)
        return await super().handle_async_request(request)
