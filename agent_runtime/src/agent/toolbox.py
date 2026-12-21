import json

from external_mcp import AgentMcpTools
from logger import logger
from models import ContentPart
from tools import BaseTool


class Toolbox:
    def __init__(self, agent_id: str, builtin_tools: list[BaseTool], external_tools: AgentMcpTools | None) -> None:
        self._agent_id = agent_id
        self._builtin_tools = builtin_tools
        self._external_tools = external_tools
        self._tools = builtin_tools

    def refresh(self) -> None:
        if not self._external_tools:
            return

        tools = list(self._builtin_tools)
        names = {tool.name for tool in tools}
        for tool in self._external_tools.tools():
            if tool.name in names:
                logger.warning(f'Skipping the MCP tool "{tool.name}" because another tool has the same name.')
                continue
            names.add(tool.name)
            tools.append(tool)
        self._tools = tools

    def schemas(self) -> list[dict]:
        return [tool.schema for tool in self._tools]

    def find(self, name: str | None) -> BaseTool | None:
        return next((tool for tool in self._tools if tool.name == name), None)

    def run(self, tool: BaseTool, arguments: str) -> str | list[ContentPart]:
        logger.info(
            f'Agent "{self._agent_id}" has triggered tool "{tool.name}" with the following arguments: {arguments}'
        )
        try:
            return tool.run(arguments)
        except Exception as e:
            logger.error(f'Tool "{tool.name}" of agent "{self._agent_id}" failed.', exc_info=e)
            return json.dumps({"error": f"Tool call failed: {e}"})

    def close(self) -> None:
        for tool in self._builtin_tools:
            tool.close()

        if self._external_tools:
            self._external_tools.close()
