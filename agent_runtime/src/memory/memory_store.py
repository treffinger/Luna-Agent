import os
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from threading import Lock

from pydantic import TypeAdapter

from clock import Clock
from models.memory import MemoryEntry, MemoryFile

from .memory_store_error import MemoryStoreError

MEMORY_FILES = TypeAdapter(list[MemoryFile])


class MemoryStore:
    def __init__(self) -> None:
        self._path = Path("/mnt/memories/memories.json")
        self._lock = Lock()

    def list_files(self) -> list[MemoryFile]:
        with self._lock:
            return self._read()

    def load_file(self, file_name: str) -> MemoryFile:
        with self._lock:
            return self._find(self._read(), file_name)

    def create_file(self, file_name: str, description: str) -> None:
        with self._edit() as files:
            if any(file.file_name == file_name for file in files):
                raise MemoryStoreError(f"Memory file {file_name} already exists.")
            files.append(MemoryFile(file_name=file_name, description=description))

    def delete_file(self, file_name: str) -> None:
        with self._edit() as files:
            files.remove(self._find(files, file_name))

    def set_description(self, file_name: str, description: str) -> None:
        with self._edit() as files:
            self._find(files, file_name).description = description

    def create_memory(self, file_name: str, content: str) -> None:
        with self._edit() as files:
            self._find(files, file_name).memories.append(MemoryEntry(last_change=Clock.now(), content=content))

    def replace_memory(self, file_name: str, text: str, new_text: str) -> None:
        with self._edit() as files:
            memories = self._find(files, file_name).memories
            matches = [(i, memory) for i, memory in enumerate(memories) if text in memory.content]
            occurrences = sum(memory.content.count(text) for _, memory in matches)

            if occurrences == 0:
                raise MemoryStoreError(f"The text was not found in memory file {file_name}.")
            if occurrences > 1:
                raise MemoryStoreError(
                    f"The text occurs {occurrences} times in memory file {file_name}. Use a longer passage."
                )

            index, memory = matches[0]
            content = memory.content.replace(text, new_text).strip()
            if content:
                memories[index] = MemoryEntry(last_change=Clock.now(), content=content)
            else:
                del memories[index]

    @contextmanager
    def _edit(self) -> Generator[list[MemoryFile]]:
        with self._lock:
            files = self._read()
            yield files
            self._write(files)

    def _find(self, files: list[MemoryFile], file_name: str) -> MemoryFile:
        for file in files:
            if file.file_name == file_name:
                return file

        existing = ", ".join(file.file_name for file in files) or "none"
        raise MemoryStoreError(f"Memory file {file_name} does not exist. Existing memory files: {existing}")

    def _read(self) -> list[MemoryFile]:
        try:
            return MEMORY_FILES.validate_json(self._path.read_bytes())
        except FileNotFoundError:
            return []
        except (OSError, ValueError) as error:
            raise MemoryStoreError(f"The memories could not be read: {error}") from error

    def _write(self, files: list[MemoryFile]) -> None:
        temporary = self._path.with_name(f"{self._path.name}.tmp")
        try:
            temporary.write_bytes(MEMORY_FILES.dump_json(files, indent=2))
            os.replace(temporary, self._path)
        except OSError as error:
            raise MemoryStoreError(f"The memories could not be saved: {error}") from error
