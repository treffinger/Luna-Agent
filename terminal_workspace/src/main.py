from mcp.server.mcpserver import MCPServer

from api import read_image, share_file, shells
from shell_pool import ShellPool
from tools import run_command

mcp = MCPServer("terminal-workspace")
shell_pool = ShellPool()
run_command.register(mcp, shell_pool)
share_file.register(mcp)
read_image.register(mcp)
shells.register(mcp, shell_pool)


if __name__ == "__main__":
    mcp.run("streamable-http", host="0.0.0.0", port=8000)
