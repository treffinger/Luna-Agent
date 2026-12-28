from typing import Annotated

from mcp.server.mcpserver import Context, MCPServer
from pydantic import Field

from models import CommandError, CommandResult
from shared_models.subagents import AGENT_ID_META_KEY
from shell_pool import ShellPool


def register(mcp: MCPServer, shells: ShellPool) -> None:
    @mcp.tool(
        description=(
            "Run a command in a persistent bash shell. "
            "Working directory, environment variables and background processes are kept between calls. "
            "Interactive input is not possible (stdin is empty). "
            "Internet access may be disabled; if the network is unreachable, do not retry downloads. "
            "Python packages are preinstalled. "
            "Installing more is usually not possible. "
            "On timeout or shell restart the result contains an additional 'error' field."
        )
    )
    async def run_command(
        command: Annotated[str, Field(description="Bash command or script")],
        timeout: Annotated[float, Field(gt=0, description="Maximum runtime in seconds")],
        context: Context,
    ) -> CommandResult | CommandError:
        agent_id = (context.request_context.meta or {}).get(AGENT_ID_META_KEY)
        if not isinstance(agent_id, str):
            raise ValueError("The request does not name the agent it comes from.")
        return await shells.get(agent_id).run(command, timeout)
