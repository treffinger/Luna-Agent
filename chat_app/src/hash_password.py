import sys
from getpass import getpass

from werkzeug.security import generate_password_hash


def main() -> None:
    password = getpass("Password: ")
    if not password:
        sys.exit("The password must not be empty.")
    if password != getpass("Repeat password: "):
        sys.exit("The passwords do not match.")

    password_hash = generate_password_hash(password, method="scrypt")
    print(f'\nSet this line under "app" in config.yml:\n\n  password-hash: "{password_hash}"')


if __name__ == "__main__":
    main()
