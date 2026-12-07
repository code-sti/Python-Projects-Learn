import hashlib
import secrets
import hmac

ITERATIONS = 600_000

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


"""test"""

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