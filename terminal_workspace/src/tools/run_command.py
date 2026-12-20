from typing import Annotated

from mcp.server.mcpserver import MCPServer
from pydantic import Field

from models import CommandError, CommandResult
from shell import Shell


def register(mcp: MCPServer) -> None:
    shell = Shell()

    @mcp.tool(
        description=(
            "Run a command in a persistent bash shell. "
            "Working directory, environment variables and background processes are kept between calls. "
            "Interactive input is not possible (stdin is empty). "
            "Internet access may be disabled; if the network is unreachable, do not retry downloads. "
            "On timeout or shell restart the result contains an additional 'error' field."
        )
    )
    async def run_command(
        command: Annotated[str, Field(description="Bash command or script")],
        timeout: Annotated[float, Field(gt=0, description="Maximum runtime in seconds")],
    ) -> CommandResult | CommandError:
        return await shell.run(command, timeout)
