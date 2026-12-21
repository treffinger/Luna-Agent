class LoginRequiredError(Exception):
    def __init__(self, server_name: str) -> None:
        super().__init__(
            f'The MCP server "{server_name}" needs a new login. '
            "The user can connect it in the settings of the web chat."
        )
