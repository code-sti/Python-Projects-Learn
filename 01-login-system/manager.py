from models import User

from security import validate_username, validate_password
from storage import load_users, save_users

from exceptions import (
    UserExistsError,
    InvalidUsernameError,
    InvalidCredentialsError,
    AccountLockedError,
    AuthError,
    NotLoggedInError,
    WeakPasswordError
)

class AuthManager:
    

    def __init__(self, path="data/users.json"):
        self._path = path
        self._users = load_users(path)
        self._current_user = None

    @property
    def current_user(self):
        if self._current_user is None:
            return None

        return self._current_user.username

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

# m = AuthManager('data/test_users.json')
# attempts = [('nobody', 'x'), ('alice', 'bad1'), ('alice', 'bad2'), ('alice', 'bad3'), ('alice', 'Str0ng#Pass99')]
# for name, pw in attempts:
#     try:
#         print('logged in:', m.login(name, pw))
#     except AuthError as e:
#         print(type(e).__name__, '-', e)

    def logout(self):
        self._current_user = None



    def _require_login(self):
        if self._current_user is None:
            raise NotLoggedInError("You must be logged in to perform this action.")


# m = AuthManager('data/test_users2.json')
# # m.register('carolina', 'Str0ng#Pass99')
# # print(m.current_user)
# m.login('carol', 'Str0ng#Pass99')
# print(m.current_user)
# m.logout()
# print(m.current_user)


    def change_password(self, old_password, new_password):

        # 1. Make sure someone is logged in
        self._require_login()

        # 2. Get the currently logged-in user
        user = self._current_user

        # 3. Check whether the account is locked
        if user.locked:
            raise AccountLockedError(
                "Your account is locked. Please contact support."
            )

        # 4. Verify the old password
        if not user.check_password(old_password):

            # Count the failed attempt
            user.record_failed_attempt()

            # Save the updated failed-attempt count
            save_users(self._path, self._users)

            raise InvalidCredentialsError(
                "Current password is incorrect."
            )

        # 5. Validate the new password
        validate_password(new_password, user.username)

        # 6. Prevent reusing the old password
        if new_password == old_password:
            raise WeakPasswordError(
                "New password must be different from the current password."
            )

        # 7. Set the new password (generates a new salt and hash)
        user.set_password(new_password)

        # 8. Reset failed attempts after successful change
        user.reset_attempts()

        # 9. Save the updated user
        save_users(self._path, self._users)
