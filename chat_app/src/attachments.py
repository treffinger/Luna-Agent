import shutil
from pathlib import Path
from uuid import UUID, uuid4

from werkzeug.datastructures import FileStorage

from shared_models.chat_elements import Attachment

ATTACHMENT_DIR = Path("/attachments")


def save(file: FileStorage) -> Attachment:
    attachment = Attachment(id=str(uuid4()), name=_safe_name(file.filename or ""))
    directory = ATTACHMENT_DIR / attachment.id
    directory.mkdir()
    try:
        file.save(directory / attachment.name)
    except Exception:
        delete(attachment)
        raise
    return attachment


def delete(attachment: Attachment) -> None:
    shutil.rmtree(ATTACHMENT_DIR / attachment.id, ignore_errors=True)


def find(file_id: UUID, name: str) -> Path | None:
    directory = ATTACHMENT_DIR / str(file_id)
    path = directory / name

    if directory.is_symlink() or path.is_symlink() or not path.is_file():
        return None
    return path


def _safe_name(filename: str) -> str:
    name = filename.replace("\\", "/").rsplit("/", 1)[-1]
    name = "".join("_" if char in "<>&" else char for char in name if char.isprintable()).strip()
    if name in ("", ".", ".."):
        return "datei"

    suffix = Path(name).suffix[:20]
    stem = name.removesuffix(Path(name).suffix).encode()[:150].decode(errors="ignore")
    return f"{stem}{suffix}"
