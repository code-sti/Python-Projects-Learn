
import json
import pytest

from manager import AuthManager
from security import (
    hash_password,
    verify_password,
    validate_password,
    validate_username,
)
from exceptions import (
    UserExistsError,
    WeakPasswordError,
    InvalidUsernameError,
    InvalidCredentialsError,
    AccountLockedError,
)


STRONG_PASSWORD = "Str0ng#Pass99"


@pytest.fixture
def manager(tmp_path):
    """
    Create a fresh AuthManager with a temporary users file
    for each test.
    """
    users_file = tmp_path / "users.json"
    return AuthManager(users_file)


# --------------------------------------------------
# TEST 1: Password hashing and verification
# --------------------------------------------------

def test_password_hashing():
    password = STRONG_PASSWORD

    salt1, hash1 = hash_password(password)
    salt2, hash2 = hash_password(password)

    # Same password should produce different salted hashes.
    assert hash1 != hash2
    assert salt1 != salt2

    # Correct password should verify successfully.
    assert verify_password(password, salt1, hash1) is True

    # Wrong password should fail verification.
    assert verify_password("WrongPassword#123", salt1, hash1) is False


# --------------------------------------------------
# TEST 2: Password validation
# --------------------------------------------------

def test_password_validation():
    # Weak password should raise an exception.
    with pytest.raises(WeakPasswordError):
        validate_password("weak")

    # Strong password should be accepted.
    assert validate_password(STRONG_PASSWORD, "alice") is True


# --------------------------------------------------
# TEST 3: Username validation
# --------------------------------------------------

def test_username_validation():
    # Username should be normalized to lowercase.
    assert validate_username(" Alice ") == "alice"

    # Invalid username should raise an exception.
    with pytest.raises(InvalidUsernameError):
        validate_username("ab")

    with pytest.raises(InvalidUsernameError):
        validate_username("alice@123")


# --------------------------------------------------
# TEST 4: Duplicate registration
# --------------------------------------------------

def test_duplicate_registration(manager):
    manager.register("alice", STRONG_PASSWORD)

    with pytest.raises(UserExistsError):
        manager.register("ALICE", STRONG_PASSWORD)


# --------------------------------------------------
# TEST 5: Successful login
# --------------------------------------------------

def test_successful_login(manager):
    manager.register("alice", STRONG_PASSWORD)

    result = manager.login("alice", STRONG_PASSWORD)

    assert result == "alice"
    assert manager.current_user == "alice"


# --------------------------------------------------
# TEST 6: Generic invalid credentials message
# --------------------------------------------------

def test_invalid_credentials_same_message(manager):
    manager.register("alice", STRONG_PASSWORD)

    # Try an unknown username.
    with pytest.raises(InvalidCredentialsError) as unknown_user:
        manager.login("unknown", "WrongPassword#123")

    # Try a known username with a wrong password.
    with pytest.raises(InvalidCredentialsError) as wrong_password:
        manager.login("alice", "WrongPassword#123")

    # Both errors should show the same message.
    assert str(unknown_user.value) == str(wrong_password.value)


# --------------------------------------------------
# TEST 7: Account lockout
# --------------------------------------------------

def test_account_lockout(manager):
    manager.register("alice", STRONG_PASSWORD)

    # Three incorrect attempts.
    for attempt in range(3):
        with pytest.raises(InvalidCredentialsError):
            manager.login("alice", "WrongPassword#123")

    # The next attempt should report that the account is locked.
    with pytest.raises(AccountLockedError):
        manager.login("alice", STRONG_PASSWORD)


# --------------------------------------------------
# TEST 8: Change password
# --------------------------------------------------

def test_change_password(manager):
    manager.register("alice", STRONG_PASSWORD)

    # Log in first.
    manager.login("alice", STRONG_PASSWORD)

    new_password = "NewPass#2026x"

    # Change the password.
    manager.change_password(STRONG_PASSWORD, new_password)

    # Old password should no longer work.
    manager.logout()

    with pytest.raises(InvalidCredentialsError):
        manager.login("alice", STRONG_PASSWORD)

    # New password should work.
    assert manager.login("alice", new_password) == "alice"


# --------------------------------------------------
# TEST 9: Plain password must not be saved
# --------------------------------------------------

def test_plain_password_not_saved(tmp_path):
    users_file = tmp_path / "users.json"

    manager = AuthManager(users_file)

    password = STRONG_PASSWORD

    manager.register("alice", password)

    # Read the actual JSON file.
    with users_file.open("r", encoding="utf-8") as file:
        saved_data = json.load(file)

    # The original password must not appear in the saved data.
    assert password not in json.dumps(saved_data)

    # A password hash must have been saved.
    assert saved_data["alice"]["password_hash"]
