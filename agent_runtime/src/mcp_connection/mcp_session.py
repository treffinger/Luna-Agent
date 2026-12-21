import asyncio
from collections.abc import AsyncGenerator, Awaitable, Callable
from concurrent.futures import Future
from contextlib import asynccontextmanager
from threading import Thread
from typing import Any

import httpx2
from mcp import Client, MCPError
from mcp.client.streamable_http import streamable_http_client
from mcp.types import CONNECTION_CLOSED

from .mcp_http_client import create_http_client
from .unwrap_error import unwrap_error

type Action = Callable[[Client], Awaitable[Any]]


class McpSession:
    def __init__(self, url: str, auth: httpx2.Auth | None = None) -> None:
        self._url = url
        self._auth = auth
        self._requests: asyncio.Queue[tuple[Action, Future] | None] = asyncio.Queue()
        self._closed = False
        self._loop = asyncio.new_event_loop()
        Thread(target=self._loop.run_forever, daemon=True).start()
        asyncio.run_coroutine_threadsafe(self._serve(), self._loop)

    def run(self, action: Action) -> Any:
        future = Future()
        self._loop.call_soon_threadsafe(self._requests.put_nowait, (action, future))
        return future.result()

    def close(self) -> None:
        self._loop.call_soon_threadsafe(self._request_close)

    def _request_close(self) -> None:
        self._closed = True
        self._requests.put_nowait(None)

    async def _serve(self) -> None:
        while not self._closed:
            request = await self._requests.get()
            if request is None:
                break
            try:
                async with self._connect() as client:
                    while request:
                        connected = await self._execute(client, *request)
                        request = await self._requests.get() if connected else None
            except Exception as e:
                if request and not request[1].done():
                    request[1].set_exception(unwrap_error(e))
        self._loop.stop()

    @asynccontextmanager
    async def _connect(self) -> AsyncGenerator[Client]:
        async with create_http_client(self._auth) as http_client:
            transport = streamable_http_client(self._url, http_client=http_client)
            async with Client(transport, mode="legacy") as client:
                yield client

    async def _execute(self, client: Client, action: Action, future: Future) -> bool:
        try:
            future.set_result(await action(client))
        except MCPError as e:
            future.set_exception(e)
            return e.code != CONNECTION_CLOSED and e.message != "Session terminated"
        except Exception as e:
            future.set_exception(e)
            return False
        return True
