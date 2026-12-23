import httpx2

TIMEOUT_SECONDS = 30
READ_TIMEOUT_SECONDS = 300


def create_http_client(
    auth: httpx2.Auth | None = None, transport: httpx2.AsyncBaseTransport | None = None
) -> httpx2.AsyncClient:
    return httpx2.AsyncClient(
        auth=auth, transport=transport, timeout=httpx2.Timeout(TIMEOUT_SECONDS, read=READ_TIMEOUT_SECONDS)
    )
