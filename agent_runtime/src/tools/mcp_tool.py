import json
from typing import Self, override

from litellm import mcp_client
from mcp import Client
from mcp.types import CallToolResult

from .base_tool import BaseTool
from .mcp_session import McpSession

MAX_OUTPUT_CHARS = 100_000
MAX_IMAGE_CHARS = 10 * 1024 * 1024 * 4 // 3
IMAGE_MIME_TYPES = ("image/png", "image/jpeg", "image/webp", "image/gif")


class McpTool(BaseTool):
    def __init__(self, session: McpSession, schema: dict) -> None:
        self.name = schema["function"]["name"]
        self._schema = schema
        self._session = session

    @classmethod
    def load(cls, url: str) -> list[Self]:
        async def load_schemas(client: Client) -> list:
            return await mcp_client.load_mcp_tools(session=client.session, format="openai")

        session = McpSession(url)
        return [cls(session, dict(schema)) for schema in session.run(load_schemas)]

    @property
    @override
    def schema(self) -> dict:
        return self._schema

    @override
    def close(self) -> None:
        self._session.close()

    @override
    def run(self, raw_args: str) -> str | list[dict]:
        try:
            args = json.loads(raw_args)
            result = self._session.run(lambda client: client.call_tool(self.name, args))
            return self._render(result)
        except Exception as e:
            return json.dumps({"error": f"Tool call failed: {e}"})

    def _render(self, result: CallToolResult) -> str | list[dict]:

        texts = []
        images = []
        for block in result.content:
            if block.type == "text":
                texts.append(block.text)
            elif block.type == "image":
                if block.mime_type in IMAGE_MIME_TYPES and len(block.data) <= MAX_IMAGE_CHARS:
                    url = f"data:{block.mime_type};base64,{block.data}"
                    images.append({"type": "image_url", "image_url": {"url": url}})
                else:
                    texts.append("[Image omitted: unsupported format or larger than 10 MB]")

        text = self._truncate("\n".join(texts))
        if not images:
            return text
        return [{"type": "text", "text": text}, *images]

    def _truncate(self, text: str) -> str:
        if len(text) <= MAX_OUTPUT_CHARS:
            return text
        return f"{text[:MAX_OUTPUT_CHARS]}\n[Output truncated: {len(text)} characters in total]"
