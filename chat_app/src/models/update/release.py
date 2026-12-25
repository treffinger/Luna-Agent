from pydantic import BaseModel, HttpUrl


class Release(BaseModel):
    tag_name: str
    html_url: HttpUrl
