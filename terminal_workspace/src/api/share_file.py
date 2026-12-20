import asyncio
import shutil
from pathlib import Path
from uuid import uuid4

from mcp.server.mcpserver import MCPServer
from pydantic import ValidationError
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from models import ShareFileRequest
from shared_models.chat_elements import Attachment

ATTACHMENT_DIR = Path("/mnt/attachments")
MAX_FILE_BYTES = 100 * 1024 * 1024


def register(mcp: MCPServer) -> None:
    @mcp.custom_route("/api/share-file", methods=["POST"])
    async def share_file(request: Request) -> Response:
        try:
            body = ShareFileRequest.model_validate_json(await request.body())
        except ValidationError:
            return _error("Invalid request body")

        try:
            attachment = await asyncio.to_thread(_copy, Path(body.path))
        except (OSError, ValueError) as e:
            return _error(str(e))
        return JSONResponse(attachment.model_dump())


def _error(text: str) -> Response:
    return JSONResponse({"error": text}, status_code=400)


def _copy(source: Path) -> Attachment:
    if not source.is_absolute():
        raise ValueError(f"The path must be absolute: {source}")
    if not source.is_file():
        raise ValueError(f"Not a file or not found: {source}")
    if source.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(f"The file is larger than {MAX_FILE_BYTES // (1024 * 1024)} MB: {source}")
    if not source.name.isprintable():
        raise ValueError(f"The file name contains unprintable characters: {source.name!r}")

    attachment = Attachment(id=str(uuid4()), name=source.name)
    directory = ATTACHMENT_DIR / attachment.id
    directory.mkdir()
    try:
        shutil.copyfile(source, directory / attachment.name)
    except Exception:
        shutil.rmtree(directory, ignore_errors=True)
        raise
    return attachment
