import os
from pathlib import Path

from cryptography.hazmat.primitives import serialization
from py_vapid import Vapid
from py_vapid.utils import b64urlencode


class VapidKeys:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            generated = Vapid()
            generated.generate_keys()
            generated.save_key(str(path))
            os.chmod(path, 0o600)
        self._vapid = Vapid.from_file(str(path))
        public_key = self._vapid.public_key
        if public_key is None:
            raise ValueError(f"The VAPID key file {path} holds no usable key.")
        self._public_key = b64urlencode(
            public_key.public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)
        )

    @property
    def vapid(self) -> Vapid:
        return self._vapid

    @property
    def public_key(self) -> str:
        return self._public_key
