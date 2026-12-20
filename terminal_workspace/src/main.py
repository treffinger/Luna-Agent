from mcp.server.mcpserver import MCPServer

from api import read_image, share_file
from tools import run_command

mcp = MCPServer("terminal-workspace")
run_command.register(mcp)
share_file.register(mcp)
read_image.register(mcp)


if __name__ == "__main__":
    mcp.run("streamable-http", host="0.0.0.0", port=8000)
