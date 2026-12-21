import asyncio
from collections.abc import AsyncGenerator
from typing import Protocol, override

import httpx2


class AccessTokenSource(Protocol):
    def access_token(self) -> str: ...

    def renew_access_token(self, rejected: str) -> str | None: ...

    def reject(self, rejected: str) -> None: ...


class AccessTokenAuth(httpx2.Auth):
    def __init__(self, source: AccessTokenSource) -> None:
        self._source = source

    @override
    async def async_auth_flow(self, request: httpx2.Request) -> AsyncGenerator[httpx2.Request, httpx2.Response]:
        token = await asyncio.to_thread(self._source.access_token)
        request.headers["Authorization"] = f"Bearer {token}"
        response = yield request
        if response.status_code != 401:
            return

        renewed = await asyncio.to_thread(self._source.renew_access_token, token)
        if renewed is not None:
            token = renewed
            request.headers["Authorization"] = f"Bearer {token}"
            response = yield request
        if response.status_code == 401:
            await asyncio.to_thread(self._source.reject, token)
