import json
from base64 import b64encode
from typing import override

from pydantic import BaseModel, Field

from models import ContentPart, ImageContent
from workspace_client import WorkspaceClient

from .tool import Tool


class ViewImageArgs(BaseModel):
    path: str = Field(description="Absolute path of the image file in the terminal workspace")


class ViewImage(Tool[ViewImageArgs]):
    def __init__(self, workspace_client: WorkspaceClient) -> None:
        self._workspace_client = workspace_client
        super().__init__(
            "view_image",
            "Look at an image file in the terminal workspace, e.g. an attachment or a chart you created. "
            "Large images are scaled down, and only the first frame of an animation is shown.",
            ViewImageArgs,
        )

    @override
    def _main(self, args: ViewImageArgs) -> str | list[ContentPart]:
        try:
            media_type, data = self._workspace_client.read_image(args.path)
        except Exception as e:
            return json.dumps({"error": f"The image could not be read: {e}"})

        return [ImageContent.from_base64(media_type, b64encode(data).decode())]
