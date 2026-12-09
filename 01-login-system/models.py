from datetime import datetime, timezone
from security import hash_password, verify_password

class User:

    def __init__(self, username):

        self.username = username

        self.__salt = ""
        self.__password_hash = ""

        self.failed_attempts = 0
        self.locked = False

        self.created_at = datetime.now(timezone.utc).isoformat()

    def set_password(self, password):
        self.__salt, self.__password_hash = hash_password(password)

    def check_password(self, password):

        return verify_password(
            password,
            self.__salt,
            self.__password_hash
        )
    
    def record_failed_attempt(self, max_attempts=3):

        self.failed_attempts += 1

        if self.failed_attempts >= max_attempts:
            self.locked = True

    def reset_attempts(self):

        self.failed_attempts = 0

    def to_dict(self):

        return {
            "username": self.username,
            "salt": self.__salt,
            "password_hash": self.__password_hash,
            "failed_attempts": self.failed_attempts,
            "locked": self.locked,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data):

        user = cls(data["username"])

        user.__salt = data["salt"]
        user.__password_hash = data["password_hash"]

        user.failed_attempts = data["failed_attempts"]
        user.locked = data["locked"]
        user.created_at = data["created_at"]

        return user

    def __repr__(self):

        return f"User(username='{self.username}', locked={self.locked})"



# u = User('alice')
# print(u)
# u.set_password('Str0ng#Pass99')
# print(u.check_password('nope'))
# for _ in range(3):
#     u.record_failed_attempt()
# print(u.locked, u.failed_attempts)
# print(repr(u))
# print(u.__dict__.keys())