from mcp_connection import unwrap_error

MAX_DESCRIPTION_CHARS = 300


def describe_error(error: BaseException) -> str:
    error = unwrap_error(error)
    return (str(error) or type(error).__name__)[:MAX_DESCRIPTION_CHARS]
