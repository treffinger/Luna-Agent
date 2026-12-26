import re

from logger import logger
from mcp_connection import McpSession

PAGE_ID_CODE = "async (page) => page.liveViewId"
PAGE_ID_PATTERN = re.compile(r'"([0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})"')


class BrowserPageTracker:
    def __init__(self, session: McpSession) -> None:
        self._session = session
        self._page_id: str | None = None

    @property
    def page_id(self) -> str | None:
        return self._page_id

    def update_after(self, tool_name: str) -> None:
        if tool_name == "browser_close":
            self._page_id = None
        elif self._page_id is None or tool_name == "browser_tabs":
            self._page_id = self._find_current_page()

    def forget(self, page_id: str) -> None:
        if self._page_id == page_id:
            self._page_id = None

    def _find_current_page(self) -> str | None:
        try:
            result = self._session.run(
                lambda client: client.call_tool("browser_run_code_unsafe", {"code": PAGE_ID_CODE})
            )
        except Exception as e:
            logger.warning("Could not find out which browser page an agent uses.", exc_info=e)
            return None

        text = "\n".join(block.text for block in result.content if block.type == "text")
        match = PAGE_ID_PATTERN.search(text)
        if match is None:
            logger.warning(f"The browser named no page for the live view: {text[:500]}")
            return None
        return match.group(1)
