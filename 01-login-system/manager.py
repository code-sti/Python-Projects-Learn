from models import User

from security import validate_username, validate_password
from storage import load_users, save_users

from exceptions import UserExistsError,AuthError

class AuthManager:
    

    def __init__(self, path="data/users.json"):
        self._path = path
        self._users = load_users(path)
        self._current_user = None

    def register(self, username, password):
        username = validate_username(username)

        if username in self._users:
            raise UserExistsError("Username already exists.")
        
        validate_password(password, username)

        user = User(username)
        user.set_password(password)

        updated_users = self._users.copy()
        updated_users[username] = user

        save_users(self._path, updated_users)

        self._users = updated_users

        return username

# m = AuthManager('data/test_users.json')
# for name, pw in [('Alice', 'Str0ng#Pass99'), ('alice', 'Another#Pass1'), ('bob', 'weak')]:
#     try:
#         print("registered",m.register(name,pw))
#     except AuthError as e:
#         print('error:',e)