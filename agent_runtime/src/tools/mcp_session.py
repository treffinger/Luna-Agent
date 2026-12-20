import asyncio
from collections.abc import Awaitable, Callable
from concurrent.futures import Future
from threading import Thread
from typing import Any

from mcp import Client, MCPError
from mcp.types import CONNECTION_CLOSED

type Action = Callable[[Client], Awaitable[Any]]


class McpSession:
    def __init__(self, url: str) -> None:
        self._url = url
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
                async with Client(self._url, mode="legacy") as client:
                    while request:
                        connected = await self._execute(client, *request)
                        request = await self._requests.get() if connected else None
            except Exception as e:
                if request and not request[1].done():
                    request[1].set_exception(e)
        self._loop.stop()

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
