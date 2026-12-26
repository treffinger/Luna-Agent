from mcp.server.mcpserver import MCPServer
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from shell_pool import ShellPool


def register(mcp: MCPServer, shells: ShellPool) -> None:
    @mcp.custom_route("/api/shells/{agent_id}", methods=["GET"])
    async def get_shell(request: Request) -> Response:
        shell = shells.find(request.path_params["agent_id"])
        if shell is None:
            return _not_found()
        return JSONResponse(shell.state().model_dump(mode="json"))

    @mcp.custom_route("/api/shells/{agent_id}", methods=["DELETE"])
    async def close_shell(request: Request) -> Response:
        if not shells.close(request.path_params["agent_id"]):
            return _not_found()
        return Response(status_code=204)


def _not_found() -> Response:
    return JSONResponse({"error": "This agent has no shell"}, status_code=404)
