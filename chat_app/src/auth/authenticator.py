from werkzeug.security import check_password_hash


class Authenticator:
    def __init__(self, password_hash: str) -> None:
        self._password_hash = password_hash

    def verify(self, password: str) -> bool:
        return check_password_hash(self._password_hash, password)
