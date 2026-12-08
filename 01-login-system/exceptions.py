class AuthError(Exception):
    """Base exception for all authentication-related errors."""
    pass


class UserExistsError(AuthError):
    """Raised when a user already exists."""

    def __init__(self, message="User already exists."):
        super().__init__(message)


class InvalidCredentialsError(AuthError):
    """Raised when the username or password is incorrect."""

    def __init__(self, message="Invalid username or password."):
        super().__init__(message)


class AccountLockedError(AuthError):
    """Raised when a user account is locked."""

    def __init__(self, message="Your account is locked."):
        super().__init__(message)


class WeakPasswordError(AuthError):
    """Raised when a password does not meet security requirements."""

    def __init__(self, message="Password is too weak."):
        super().__init__(message)


class InvalidUsernameError(AuthError):
    """Raised when a username is invalid."""

    def __init__(self, message="Invalid username."):
        super().__init__(message)


class NotLoggedInError(AuthError):
    """Raised when an unauthenticated user tries to access a protected resource."""

    def __init__(self, message="You must be logged in to perform this action."):
        super().__init__(message)

class StorageError(AuthError):
    """Raised When an error to save or load in file"""

    def __init__(self, *args):
        super().__init__(*args)
# test
# from exceptions import *

# try:
#     raise UserExistsError()
# except AuthError as e:
#     print(type(e).__name__, '-', e)

# print(issubclass(WeakPasswordError, AuthError))