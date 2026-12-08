from models import User

from security import validate_username, validate_password
from storage import load_users, save_users

from exceptions import (
    UserExistsError,
    InvalidUsernameError,
    InvalidCredentialsError,
    AccountLockedError,
    AuthError
)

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




    
    def login(self, username, password):

        # 1. Normalize username
        try:
            username = validate_username(username)

        except InvalidUsernameError:
            raise InvalidCredentialsError(
                "Invalid username or password."
            )

        # 2. Find user
        user = self._users.get(username)

        if user is None:
            raise InvalidCredentialsError(
                "Invalid username or password."
            )

        # 3. Check whether account is locked
        if user.locked:
            raise AccountLockedError(
                "Your account is locked. Please contact support."
            )

        # 4. Verify password
        if not user.check_password(password):

            # Record failed attempt
            user.record_failed_attempt()

            # Save updated failed attempts
            save_users(self._path, self._users)

            raise InvalidCredentialsError(
                "Invalid username or password."
            )

            # 5. Successful login: reset failed attempts
            user.reset_attempts()

            # Save reset attempts
            save_users(self._path, self._users)

            # Set current logged-in user
            self._current_user = user

            # Return username
            return username

m = AuthManager('data/test_users.json')
attempts = [('nobody', 'x'), ('alice', 'bad1'), ('alice', 'bad2'), ('alice', 'bad3'), ('alice', 'Str0ng#Pass99')]
for name, pw in attempts:
    try:
        print('logged in:', m.login(name, pw))
    except AuthError as e:
        print(type(e).__name__, '-', e)