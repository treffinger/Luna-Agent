from pydantic import BaseModel


class McpLoginStart(BaseModel):
    redirect_uri: str
