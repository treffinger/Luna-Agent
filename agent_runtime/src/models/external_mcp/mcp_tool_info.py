from pydantic import BaseModel


class McpToolInfo(BaseModel):
    name: str
    description: str = ""
