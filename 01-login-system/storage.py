
import json
import os
from pathlib import Path

from models import User
from exceptions import StorageError


def load_users(path):
    """Load users from a JSON file."""

    path = Path(path)

    if not path.exists():
        return {}

    try:
        with path.open("r", encoding="utf-8") as file:
            users_data = json.load(file)

    except json.JSONDecodeError as error:
        raise StorageError(
            "The users file is corrupted or contains invalid JSON."
        ) from error

    except OSError as error:
        raise StorageError(
            "Unable to read the users file."
        ) from error

    if not isinstance(users_data, dict):
        raise StorageError("Invalid users file format.")

    users = {}

    try:
        for username, user_data in users_data.items():

            if not isinstance(user_data, dict):
                raise ValueError("Invalid user data.")

            user = User.from_dict(user_data)

            if user.username != username:
                raise ValueError("Username mismatch.")

            users[username] = user

    except (KeyError, TypeError, ValueError) as error:
        raise StorageError(
            "The users file contains invalid user data."
        ) from error

    return users


def save_users(path, users):
    """Save users to a JSON file safely."""

    path = Path(path)

    # Create the parent directory if necessary.
    path.parent.mkdir(parents=True, exist_ok=True)

    # Convert User objects into dictionaries.
    users_data = {}

    for username, user in users.items():
        users_data[username] = user.to_dict()

    # Create a temporary file in the same directory.
    temp_path = path.with_name(path.name + ".tmp")

    try:
        # Write the new data to the temporary file.
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(
                users_data,
                file,
                indent=4,
                ensure_ascii=False
            )

            file.flush()
            os.fsync(file.fileno())

        # Restrict permissions on macOS and Linux.
        if os.name == "posix":
            os.chmod(temp_path, 0o600)

        # Replace the original file.
        os.replace(temp_path, path)

    except (OSError, TypeError, ValueError) as error:

        # Remove temporary file if saving fails.
        try:
            temp_path.unlink(missing_ok=True)
        except OSError:
            pass

        raise StorageError(
            "Unable to save users. Please check file permissions and disk space."
        ) from error

# u = User('alice')
# u.set_password('Str0ng#Pass99')
# save_users('data/users.json', {'alice': u})

# users = load_users('data/users.json')
# print(list(users))
# print(users['alice'].check_password("Str0ng#Pass99"))