from typing import Literal, Self

from pydantic import BaseModel

from .image_url import ImageUrl


class ImageContent(BaseModel):
    type: Literal["image_url"] = "image_url"
    image_url: ImageUrl

    @classmethod
    def from_base64(cls, media_type: str, data: str) -> Self:
        return cls(image_url=ImageUrl(url=f"data:{media_type};base64,{data}"))
