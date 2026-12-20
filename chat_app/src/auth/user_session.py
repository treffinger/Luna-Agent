from flask import session


class UserSession:
    @staticmethod
    def is_authenticated() -> bool:
        return session.get("authenticated") is True

    @staticmethod
    def start() -> None:
        session.clear()
        session["authenticated"] = True
        session.permanent = True

    @staticmethod
    def end() -> None:
        session.clear()
