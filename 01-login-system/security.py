import hashlib
import secrets
import hmac
import string
import re

from exceptions import WeakPasswordError, InvalidUsernameError

ITERATIONS = 600_000

def validate_password(password, username=''):

    if len(password) < 10:
        raise WeakPasswordError(
            "Password must be at least 10 characters long."
        )

    if not any(c.isupper() for c in password):
        raise WeakPasswordError(
            "Password must contain an uppercase letter."
        )

    if not any(c.islower() for c in password):
        raise WeakPasswordError(
            "Password must contain a lowercase letter."
        )

    if not any(c.isdigit() for c in password):
        raise WeakPasswordError(
            "Password must contain a digit."
        )

    if not any(c in string.punctuation for c in password):
        raise WeakPasswordError(
            "Password must contain a special character."
        )

    if username and username.lower() in password.lower():
        raise WeakPasswordError(
            "Password must not contain your username."
        )

    common_passwords = {
        "password",
        "12345678",
        "qwerty123"
    }

    if password.lower() in common_passwords:
        raise WeakPasswordError(
            "This password is too common. Choose another one."
        )

    return True


# """test - password strength validation"""
# for pw in ['abc', 'password123', 'alllowercase1!', 'Str0ng#Pass99']:
#     try:
#         validate_password(pw, 'alice')
#         print(pw, '-> accepted')
#     except WeakPasswordError as e:
#         print(pw, '-> rejected:', e)


def validate_username(username):

    # Remove extra spaces and convert to lowercase
    name = username.strip().lower()

    # Check username format
    if not re.fullmatch('[a-z0-9_]{3,20}', name):
        raise InvalidUsernameError(
            "Username must contain 3-20 characters (letters, numbers, underscores only)."
        )

    # Return cleaned username
    return name


def hash_password(password):

    # Generate random 16-byte salt
    salt = secrets.token_bytes(16)

    # Convert password into bytes
    password_bytes = password.encode('utf-8')

    # Generate password hash
    password_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password_bytes,
        salt,
        ITERATIONS
    )
    # Convert bytes into hexadecimal strings
    salt_hex = salt.hex()
    hash_hex = password_hash.hex()

    # Return salt and hash
    return salt_hex, hash_hex

def verify_password(password, salt_hex, hash_hex):
    try:
        # Convert stored salt into bytes
        salt = bytes.fromhex(salt_hex)

        # Generate hash using entered password
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            ITERATIONS
        )
        # Compare generated hash with stored hash
        return hmac.compare_digest(password_hash.hex(), hash_hex)

    except (ValueError, TypeError):
        return False




# """test : for password hashing"""

# import time
# from security import hash_password, verify_password
# start = time.perf_counter()
# salt, h = hash_password('MyPass#123')
# print('time:', round(time.perf_counter() - start, 2), 'seconds')
# print(salt,h)
# print(verify_password('MyPass#123', salt, h))
# print(verify_password('wrong', salt, h))
# salt2, h2 = hash_password('MyPass#123')
# print(h == h2)


    