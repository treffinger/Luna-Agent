import asyncio
from io import BytesIO
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from PIL import Image, ImageOps
from pydantic import ValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from models import ReadImageRequest

MAX_FILE_BYTES = 100 * 1024 * 1024
MAX_EDGE_PIXELS = 2000
MAX_PNG_BYTES = 3_500_000
JPEG_QUALITY = 85


def register(mcp: MCPServer) -> None:
    @mcp.custom_route("/api/read-image", methods=["POST"])
    async def read_image(request: Request) -> Response:
        try:
            body = ReadImageRequest.model_validate_json(await request.body())
        except ValidationError:
            return _error("Invalid request body")

        try:
            media_type, data = await asyncio.to_thread(_encode, Path(body.path))
        except Exception as e:
            return _error(str(e))
        return Response(data, media_type=media_type)


def _error(text: str) -> Response:
    return JSONResponse({"error": text}, status_code=400)


def _encode(source: Path) -> tuple[str, bytes]:
    if not source.is_absolute():
        raise ValueError(f"The path must be absolute: {source}")
    if not source.is_file():
        raise ValueError(f"Not a file or not found: {source}")
    if source.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(f"The file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB: {source}")

    image = _load(source)
    data = _save(image, "PNG")
    if len(data) <= MAX_PNG_BYTES:
        return "image/png", data

    if image.mode == "RGBA":
        background = Image.new("RGBA", image.size, "white")
        image = Image.alpha_composite(background, image).convert("RGB")
    return "image/jpeg", _save(image, "JPEG", quality=JPEG_QUALITY)


def _load(source: Path) -> Image.Image:
    with Image.open(source) as original:
        image = ImageOps.exif_transpose(original)

    if image.mode.startswith("I;16"):
        image = image.point(lambda value: value / 256).convert("L")

    image = image.convert("RGBA" if image.has_transparency_data else "RGB")
    image.thumbnail((MAX_EDGE_PIXELS, MAX_EDGE_PIXELS))
    return image


def _save(image: Image.Image, image_format: str, **options: int) -> bytes:
    buffer = BytesIO()
    image.save(buffer, image_format, **options)
    return buffer.getvalue()
