# Python Login System --- Learning Notes

A step-by-step record of the concepts, design decisions, and development
process used to build this command-line authentication project.

> **Project goal:** Build a small Python login system that supports
> registration, secure password storage, login, account lockout, logout,
> password changes, a command-line menu, Git workflow, and automated
> tests.

------------------------------------------------------------------------

## Project roadmap

  -----------------------------------------------------------------------
  Step                    What we built           Main concepts
  ----------------------- ----------------------- -----------------------
  1                       Project setup and       Folders, files,
                          structure               modules, virtual
                                                  environments

  2                       Python                  `pip`,
                          package/dependency      `requirements.txt`,
                          setup                   reproducible setup

  3                       Custom authentication   Classes, inheritance,
                          exceptions              `raise`, `try/except`

  4                       Password security       Hashing, salt, PBKDF2,
                                                  constant-time
                                                  comparison

  5                       Username and password   Functions, conditions,
                          validation              strings, regex, `any()`

  6                       User model              Classes, objects,
                                                  encapsulation, methods,
                                                  JSON conversion

  7                       JSON storage            Files, `pathlib`, JSON,
                                                  exception handling,
                                                  safe writes

  8                       Registration            Validation order,
                                                  dictionaries, object
                                                  creation, persistence

  9                       Login and account       Authentication flow,
                          lockout                 failed attempts, state
                                                  changes

  10                      Logout and session      `None`, properties,
                          tracking                helper methods,
                                                  in-memory state

  11                      Change password         Re-authentication,
                                                  validation, new
                                                  salt/hash

  12                      Command-line interface  `input()`, `getpass`,
                                                  menu loop, logging,
                                                  Ctrl+C

  13                      Git secrets exercise    Git history, commits,
                                                  reset, branch cleanup

  14                      Automated tests         pytest, fixtures,
                                                  `tmp_path`, assertions,
                                                  expected exceptions

  15                      Project finish and      README, `.gitignore`,
                          release                 Git review, release
                                                  tags
  -----------------------------------------------------------------------

The exact numbering can be adjusted to match the order in your
repository's commit history.

------------------------------------------------------------------------

# Part 1 --- Project setup and structure

## What we wanted

Start with a clean project where each file has one clear responsibility.
Instead of writing the whole application in one large Python file, we
divided it into modules.

## Concepts learned

-   **Project directory:** The main folder containing the application.
-   **Module:** A Python file that can be imported by another Python
    file.
-   **Import:** `from security import validate_password` makes a
    function available in another module.
-   **Separation of concerns:** Each module handles a particular
    responsibility.
-   **Virtual environment:** An isolated Python environment for project
    dependencies.
-   **Terminal commands:** Creating folders, files, running Python, and
    installing packages.

## Project structure

``` text
login-system/
├── main.py
├── manager.py
├── security.py
├── storage.py
├── user.py              # or models.py, depending on the project
├── auth_errors.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── users.json
└── tests/
    └── test_auth.py
```

## Process

1.  Create the project directory.
2.  Create a Python virtual environment.
3.  Activate the environment.
4.  Create the module files.
5.  Decide which module owns each responsibility.
6.  Initialise Git and make small, meaningful commits as features are
    completed.

------------------------------------------------------------------------

# Part 2 --- Custom exceptions (`auth_errors.py`)

## What we wanted

Create meaningful errors for authentication problems instead of using
generic exceptions everywhere.

## Concepts learned

-   **Exception:** An object representing an error or exceptional
    situation.
-   **`raise`:** Stops normal execution and raises an exception.
-   **`try/except`:** Handles an exception so the program can respond
    instead of crashing.
-   **Class inheritance:** A child class receives behaviour from its
    parent class.
-   **Exception hierarchy:** Related errors can share a common parent.

## Exception hierarchy

``` text
Exception
└── AuthError
    ├── UserExistsError
    ├── InvalidCredentialsError
    ├── AccountLockedError
    ├── WeakPasswordError
    ├── InvalidUsernameError
    ├── NotLoggedInError
    └── StorageError
```

Example:

``` python
class AuthError(Exception):
    pass


class WeakPasswordError(AuthError):
    pass
```

Because `WeakPasswordError` inherits from `AuthError`, this catches it:

``` python
try:
    validate_password("weak")
except AuthError as error:
    print(error)
```

## Why this design?

The manager can raise specific errors, while the command-line interface
can catch all expected authentication errors through one parent class.

------------------------------------------------------------------------

# Part 3 --- Password hashing and verification (`security.py`)

## What we wanted

Never store a user's original password. Store a salted password hash and
verify future login attempts against it.

## Concepts learned

-   **Plaintext:** The original readable password.
-   **Hashing:** Transforming data into a fixed-length digest.
-   **Salt:** Random data added to a password before hashing.
-   **PBKDF2:** A password-based key derivation function that repeats
    hashing many times to make guessing more expensive.
-   **HMAC-SHA-256:** The hash algorithm used by PBKDF2 in this project.
-   **Encoding:** `password.encode("utf-8")` converts a string into
    bytes.
-   **Hexadecimal:** `.hex()` converts bytes into a readable hexadecimal
    string.
-   **Randomness:** `secrets.token_bytes()` generates cryptographically
    strong random bytes.
-   **Constant-time comparison:** `hmac.compare_digest()` compares
    values in a way designed to reduce timing leaks.

## Hashing process

1.  Receive the password.
2.  Generate a random salt.
3.  Convert the password string into bytes.
4.  Derive a password hash using PBKDF2-HMAC-SHA-256.
5.  Convert the salt and hash to hexadecimal strings.
6.  Store the salt and hash, never the original password.

Simplified example:

``` python
import hashlib
import secrets

ITERATIONS = 600_000

def hash_password(password):
    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        ITERATIONS
    )

    return salt.hex(), password_hash.hex()
```

## Verification process

1.  Read the stored salt.
2.  Convert the salt from hexadecimal back into bytes with
    `bytes.fromhex()`.
3.  Hash the password entered at login using the same algorithm and
    iteration count.
4.  Compare the new hash with the stored hash using
    `hmac.compare_digest()`.
5.  Return `True` for a match or `False` otherwise.

Important: hashing is not encryption. A password hash is not meant to be
decrypted.

------------------------------------------------------------------------

# Part 4 --- Password and username validation (`security.py`)

## What we wanted

Reject weak passwords and invalid usernames before creating or saving a
user.

## Concepts learned

-   `len(value)`: Counts characters.
-   `if`: Runs code only when a condition is true.
-   `any()`: Returns `True` if at least one item in an iterable
    satisfies a condition.
-   `for` inside `any()`: Checks characters one by one.
-   `.isupper()`: Checks for uppercase characters.
-   `.islower()`: Checks for lowercase characters.
-   `.isdigit()`: Checks for digits.
-   `string.punctuation`: Provides punctuation characters.
-   `.strip()`: Removes whitespace from the beginning and end.
-   `.lower()`: Converts text to lowercase.
-   **Regex:** A pattern used to validate text.
-   `re.fullmatch()`: Requires the entire string to match the pattern.
-   `raise`: Rejects invalid input with a specific exception.

Example password checks:

``` python
if len(password) < 10:
    raise WeakPasswordError("Password is too short.")

if not any(char.isupper() for char in password):
    raise WeakPasswordError("Password needs an uppercase letter.")
```

Example username pattern:

``` python
re.fullmatch(r"[a-z0-9_]{3,20}", username)
```

This pattern allows 3--20 lowercase letters, digits, or underscores.

## Why normalize usernames?

`"Alice"`, `"alice"`, and `" alice "` should resolve to the same
username. Normalizing before checking for duplicates prevents accounts
that differ only by case or surrounding spaces.

------------------------------------------------------------------------

# Part 5 --- User model (`user.py` or `models.py`)

## What we wanted

Represent one registered account as a Python object. The object holds
the user's account data and provides methods for password checking and
failed-login tracking.

## Concepts learned

-   **Class:** A blueprint for creating objects.
-   **Object/instance:** A specific object created from a class.
-   `__init__`: Initialises a new object.
-   `self`: Refers to the current object.
-   **Instance attribute:** Data stored on an object.
-   **Method:** A function defined inside a class.
-   **Encapsulation:** Keeping related data and behaviour together.
-   **Name mangling:** A double-underscore attribute such as
    `self.__password_hash` is internally renamed by Python. This is not
    strong security.
-   `@classmethod`: A method that receives the class as `cls`.
-   `datetime`: Used to record the account creation time.
-   `__repr__`: Provides a developer-facing representation of an object.

## Main user attributes

-   `username`
-   `__salt`
-   `__password_hash`
-   `failed_attempts`
-   `locked`
-   `created_at`

## Main methods

  -----------------------------------------------------------------------
  Method                              Responsibility
  ----------------------------------- -----------------------------------
  `set_password()`                    Hash a password and store its salt
                                      and hash

  `check_password()`                  Verify a password

  `record_failed_attempt()`           Increase failed attempts and lock
                                      at the limit

  `reset_attempts()`                  Reset the failure counter

  `to_dict()`                         Convert the object into
                                      JSON-compatible data

  `from_dict()`                       Rebuild a user object from a
                                      dictionary

  `__repr__()`                        Display safe identifying
                                      information for debugging
  -----------------------------------------------------------------------

## Object-to-dictionary conversion

JSON cannot directly save a custom Python object. `to_dict()` converts
the object's data into basic types such as strings, numbers, booleans,
and dictionaries.

`from_dict()` performs the reverse operation.

------------------------------------------------------------------------

# Part 6 --- JSON storage (`storage.py`)

## What we wanted

Load user accounts from a JSON file and save updated accounts safely.

## Concepts learned

-   **JSON:** A text format for storing structured data.
-   `json.dump()`: Writes Python data into a JSON file.
-   `json.load()`: Reads JSON from a file and creates Python data.
-   `json.dumps()`: Converts Python data into a JSON string.
-   `Path`: A `pathlib` object for working with filesystem paths.
-   `.exists()`: Checks whether a path exists.
-   `.open()`: Opens a file.
-   `with`: Ensures a file is closed after its block finishes.
-   `mkdir(parents=True, exist_ok=True)`: Creates missing parent folders
    without failing if they already exist.
-   `flush()`: Pushes buffered Python output toward the operating
    system.
-   `os.fsync()`: Requests that file data be synchronised to storage.
-   `os.replace()`: Replaces a destination file with another file.
-   `os.chmod()`: Changes file permissions on supported systems.
-   **Temporary file:** Write the new data to a temporary file before
    replacing the original.
-   **Exception chaining:** `raise StorageError(...) from error`
    preserves the original error as its cause.

## Loading process

1.  Convert the supplied path to a `Path`.
2.  If the file doesn't exist, return an empty dictionary.
3.  Open and parse the JSON.
4.  Convert each saved user dictionary into a `User` object.
5.  Return a dictionary mapping usernames to user objects.
6.  Convert file or malformed-data problems into a friendly
    `StorageError`.

## Saving process

1.  Create the parent directory if needed.
2.  Convert each `User` object with `to_dict()`.
3.  Write the dictionary to a temporary JSON file.
4.  Flush and synchronise the file.
5.  Apply restrictive permissions where supported.
6.  Replace the original file with the temporary file.
7.  If saving fails, clean up the temporary file and raise
    `StorageError`.

The temporary-file approach reduces the chance of leaving a partially
written users file. It is not a complete guarantee against every
hardware or filesystem failure.

------------------------------------------------------------------------

# Part 7 --- Registration (`manager.py`)

## What we wanted

Create a new account only after validating its username and password and
checking that the username is unique.

## Concepts learned

-   **Manager/service class:** Coordinates operations across validation,
    user objects, and storage.
-   `.copy()`: Creates a shallow copy of a dictionary.
-   `.get()`: Reads a dictionary value and returns a default such as
    `None` when the key is missing.
-   **Validation order:** Check input before changing application data.
-   **Persistence:** Saving application state so it survives after the
    program closes.

## Registration process

1.  Validate and normalize the username.
2.  Check whether it already exists.
3.  Validate the password.
4.  Create a `User` object.
5.  Hash and set the password.
6.  Copy the existing users dictionary.
7.  Add the new user to the copied dictionary.
8.  Save the updated dictionary.
9.  Replace the manager's in-memory dictionary only after saving
    succeeds.
10. Return the normalized username.

Why save before replacing the manager's dictionary? If saving fails, the
manager's dictionary remains unchanged by this registration operation.

------------------------------------------------------------------------

# Part 8 --- Login and account lockout (`manager.py`)

## What we wanted

Verify credentials, record failed attempts, and lock an account after
three incorrect passwords.

## Concepts learned

-   **Authentication:** Checking that someone is who they claim to be.
-   `.get()`: Looking up a user without causing a `KeyError` when the
    username doesn't exist.
-   **State:** Information that changes while the program runs, such as
    failed attempts and lock status.
-   **Generic error messages:** Returning the same message for an
    unknown username and an incorrect password helps reduce username
    enumeration.
-   **Lockout:** Preventing further login attempts after a defined
    number of failures.

## Login process

1.  Normalize the supplied username.
2.  If username validation fails, return the generic invalid-credentials
    error.
3.  Look up the user.
4.  If no user exists, return the same generic error.
5.  If the account is locked, raise `AccountLockedError`.
6.  Verify the supplied password.
7.  If incorrect, increment failed attempts and save the updated user
    data.
8.  If the threshold is reached, mark the account as locked.
9.  If correct, reset failed attempts and save.
10. Set the current user and return the username.

In this project, the third incorrect attempt raises the generic
invalid-credentials error while setting the locked state. A subsequent
attempt reports that the account is locked.

------------------------------------------------------------------------

# Part 9 --- Logout and session tracking (`manager.py`)

## What we wanted

Remember which user is currently logged in while the application is
running.

## Concepts learned

-   `None`: Represents the absence of a value.
-   `@property`: Allows a method to be accessed like an attribute.
-   **Session:** The current logged-in state.
-   **Helper method:** A method used internally by other methods.
-   Leading underscore convention: `_require_login()` signals that a
    method is intended for internal use.

## Methods

-   `logout()` sets `_current_user` to `None`.
-   `current_user` returns the username if someone is logged in;
    otherwise it returns `None`.
-   `_require_login()` raises `NotLoggedInError` when no user is logged
    in.

This project's session is only in memory. It ends when the program exits
and is not shared between separate `AuthManager` instances.

------------------------------------------------------------------------

# Part 10 --- Change password (`manager.py`)

## What we wanted

Allow a logged-in user to change their password after proving they know
the current password.

## Concepts learned

-   **Re-authentication:** Asking for the current password before a
    sensitive action.
-   Reusing validation functions instead of duplicating validation
    logic.
-   Generating a new salt when setting a new password.
-   Replacing stored credentials.
-   Resetting failed-attempt counters after a successful password
    change.

## Change-password process

1.  Confirm that a user is logged in.
2.  Get the current user object.
3.  Check whether the account is locked.
4.  Verify the old password.
5.  If incorrect, record and save a failed attempt.
6.  Validate the new password.
7.  Reject a new password that is identical to the old password.
8.  Hash the new password with a newly generated salt.
9.  Reset failed attempts.
10. Save the updated user data.

A successful password change keeps the current session active in this
version of the project.

------------------------------------------------------------------------

# Part 11 --- Command-line interface (`main.py`)

## What we wanted

Give users a menu to register, log in, change their password, log out,
and exit.

## Concepts learned

-   `input()`: Reads normal text input.
-   `getpass.getpass()`: Reads password input without echoing the typed
    password in a supported terminal.
-   `while True`: Repeats the menu until the program exits.
-   `break`: Exits a loop.
-   `if / elif / else`: Chooses an action based on the menu option.
-   Functions: Keep each menu action in a separate reusable block.
-   `logging`: Records unexpected technical errors for developers.
-   `logging.exception()`: Records exception details, including
    traceback, in the log.
-   `KeyboardInterrupt`: The exception raised when the user presses
    Ctrl+C.
-   `if __name__ == "__main__"`: Runs application startup code only when
    the file is executed directly.

## Menu actions

  -----------------------------------------------------------------------
  Function                            What it does
  ----------------------------------- -----------------------------------
  `register_user(manager)`            Reads username/password and calls
                                      `manager.register()`

  `login_user(manager)`               Reads credentials and calls
                                      `manager.login()`

  `change_user_password(manager)`     Reads old/new passwords and calls
                                      `manager.change_password()`

  `logout_user(manager)`              Calls `manager.logout()`

  `show_menu(manager)`                Displays the current session and
                                      menu options

  `main()`                            Creates one manager and runs the
                                      menu loop
  -----------------------------------------------------------------------

## Error handling

-   Catch `AuthError` to display expected authentication errors.
-   Catch `ValueError` to display invalid input such as an overlong
    password.
-   Catch unexpected `Exception` and show a generic message to the user.
-   Log technical details without logging passwords.
-   Catch `KeyboardInterrupt` at the application entry point to exit
    cleanly.

## Password input limit

The project uses a maximum password length such as 128 characters. The
CLI checks the length after reading input and before passing it to the
manager. This limits what the application processes, though it does not
limit what the terminal initially accepts.

------------------------------------------------------------------------

# Part 12 --- Git secrets exercise

## What we wanted

See why deleting a file in a later commit does not remove its contents
from earlier Git history.

## Concepts learned

-   **Repository:** The Git-managed project.
-   **Branch:** A movable reference to a line of commits.
-   `git switch -c`: Creates and switches to a new branch.
-   `git add`: Stages changes.
-   `git commit`: Records a snapshot.
-   `git rm`: Removes a tracked file and stages its deletion.
-   `git log -p`: Displays commit history and changes.
-   `HEAD`: Refers to the current commit.
-   `HEAD~2`: Refers to the commit two ancestors before `HEAD`.
-   `git reset --hard`: Moves the branch and resets the working tree and
    staging area.
-   `git branch -D`: Force-deletes a local branch.

## Experiment process

Use only a fake secret:

``` bash
git switch -c experiment/leaked-secret
echo "admin password: FakePass#123" > notes.txt
git add notes.txt
git commit -m "Add notes"

git rm notes.txt
git commit -m "Remove notes"

git log -p
```

The fake password remains visible in the earlier commit even though the
file is deleted from the latest version.

For an unpushed disposable experiment branch:

``` bash
git reset --hard HEAD~2
git log --oneline
git switch main
git branch -D experiment/leaked-secret
```

**Never use `git reset --hard` casually.** It can discard uncommitted
work. The exercise assumes the two commits are disposable and the branch
has not been pushed.

## Real-secret response

If a real credential is ever pushed:

1.  Treat it as compromised.
2.  Revoke or rotate it immediately.
3.  Investigate where it may have been used.
4.  Clean repository history with an appropriate tool such as
    `git filter-repo`.
5.  Coordinate with collaborators because other clones and copies may
    still contain the old secret.

Removing a secret from Git history does not make an already exposed
credential safe again.

## Prevention

-   Add `.env`, logs, and local data files to `.gitignore`.
-   Keep real credentials in environment variables or a secret manager.
-   Commit `.env.example` with fake placeholder values.
-   Review `git status` before committing.
-   Review staged changes with `git diff --cached`.

------------------------------------------------------------------------

# Part 13 --- Automated testing with pytest

## What we wanted

Automatically check the application's important behaviours instead of
repeating manual tests after every code change.

## Concepts learned

-   **Test:** A small piece of code that checks expected behaviour.
-   `pytest`: A Python testing framework.
-   `assert`: Checks whether a condition is true.
-   `pytest.raises()`: Checks whether code raises an expected exception.
-   **Fixture:** Reusable test setup.
-   `@pytest.fixture`: Marks a function as a fixture.
-   `tmp_path`: A built-in pytest fixture that supplies a separate
    temporary directory to each test.
-   **Isolation:** One test should not depend on another test's data.
-   **Regression testing:** Re-running tests to check that new changes
    have not broken existing behaviour.

## Installation and execution

``` bash
python -m pip install pytest
python -m pip freeze > requirements.txt
python -m pytest -v
```

## Test fixture example

``` python
@pytest.fixture
def manager(tmp_path):
    users_file = tmp_path / "users.json"
    return AuthManager(users_file)
```

Every test that requests `manager` receives an `AuthManager` using a
temporary users file.

## Nine core tests

1.  Hashing: same password creates different salted hashes; correct
    verification succeeds and wrong verification fails.
2.  Password validation: weak password is rejected; strong password is
    accepted.
3.  Username validation: invalid usernames are rejected; valid usernames
    are normalized.
4.  Duplicate registration: registering the same normalized username
    twice raises `UserExistsError`.
5.  Successful login: correct credentials log in the user.
6.  Generic login errors: unknown username and incorrect password return
    the same message.
7.  Lockout: three failed attempts lock the account; a later
    correct-password attempt is rejected.
8.  Change password: the old password stops working and the new one
    works.
9.  Storage: saved JSON contains a password hash but not the plaintext
    password.

## Example test

``` python
def test_duplicate_registration(manager):
    manager.register("alice", STRONG_PASSWORD)

    with pytest.raises(UserExistsError):
        manager.register("ALICE", STRONG_PASSWORD)
```

The test passes only if the second registration raises the expected
exception.

------------------------------------------------------------------------

# Part 14 --- Documentation, Git review, and release

## What we wanted

Make the project understandable to another developer and prepare a
versioned release.

## Concepts learned

-   **README:** Explains the purpose, setup, usage, tests, and
    limitations of a project.
-   **`.gitignore`:** Tells Git which untracked files and folders to
    ignore.
-   `git status`: Shows working-tree and staging status.
-   `git log --oneline --graph --decorate --all`: Shows commit history
    and branch relationships.
-   `git branch --merged main`: Lists branches already merged into
    `main`.
-   `git branch --no-merged main`: Lists branches not merged into
    `main`.
-   `git ls-files`: Lists files currently tracked by Git.
-   `git check-ignore -v`: Shows which ignore rule applies to a path.
-   **Git tag:** A named reference to a specific commit, often used for
    releases.
-   **Semantic versioning:** A common version format such as `1.0.0`.

## Final review commands

``` bash
git status
git branch --merged main
git branch --no-merged main
git log --oneline --graph --decorate --all
git ls-files
git ls-files data/ .env
```

If `data/` or `.env` is already tracked, adding it to `.gitignore` is
not enough. Remove it from the index while keeping the local file:

``` bash
git rm -r --cached data/
git rm --cached .env
```

Only run the relevant command if the path is tracked.

## Create a release tag

``` bash
git switch main
git tag -a v1.0 -m "First working version"
git tag
git show v1.0
```

To publish the tag to the remote repository:

``` bash
git push origin v1.0
```

------------------------------------------------------------------------

# Overall application flow

This diagram summarises how the modules work together.

``` text
                 User
                  |
                  v
              main.py
          (CLI and menu input)
                  |
                  v
             manager.py
       (authentication workflows)
          /       |        \
         v        v         v
    security.py user.py  storage.py
    (validation  (account  (JSON file
     and hashes)  object)   handling)
         |         |          |
         +---------+----------+
                   |
                   v
             users.json
        (salt, hash, account data)
```

## Registration flow

``` text
User enters username and password
                |
                v
       Validate username
                |
                v
       Check duplicate user
                |
                v
       Validate password
                |
                v
        Create User object
                |
                v
       Hash password + salt
                |
                v
         Save to JSON file
                |
                v
       Show registration success
```

## Login flow

``` text
User enters credentials
          |
          v
   Normalize username
          |
          v
     Find the user
          |
          v
   Is account locked?
      /         \
    Yes          No
     |            |
     v            v
 Show locked   Verify password
 message          |
             /         \
          Wrong        Correct
            |             |
            v             v
      Increase        Reset failed
       failures        attempts
            |             |
            v             v
       Lock at 3       Start session
            |             |
            v             v
      Save JSON      Login success
```

------------------------------------------------------------------------

# Important security limitations and future improvements

This project is a learning application, not a production-ready
authentication service. Some useful next improvements are:

1.  **Session expiry:** Automatically expire inactive sessions.
2.  **Persistent sessions:** Use a carefully designed session store if
    sessions must survive application restarts.
3.  **Account recovery:** Add a secure administrator or recovery process
    for locked accounts.
4.  **Safer password-change persistence:** Avoid leaving in-memory
    account state changed if saving the new password fails.
5.  **Concurrent access:** Use a database and transaction/locking
    strategy rather than a shared JSON file if multiple processes may
    modify accounts.
6.  **Rate limiting:** Add controls beyond a simple per-account counter.
7.  **Security testing:** Add tests for malformed JSON, storage
    failures, lockout edge cases, and unexpected input.
8.  **Audit logging:** Record security events without recording
    passwords, hashes, salts, or other credentials.
9.  **Configuration:** Move configurable settings into environment-based
    configuration where appropriate.
10. **Production password storage:** Review current password-storage
    recommendations and consider a dedicated password-hashing library
    such as Argon2id for a production system.

------------------------------------------------------------------------

# Final learning checklist

Use this checklist to confirm that you can explain the project, not just
run it.

-   [ ] I can explain why the project is split into modules.
-   [ ] I can explain exception inheritance and why `AuthError` is the
    parent exception.
-   [ ] I can explain the difference between hashing and encryption.
-   [ ] I can explain what a salt does and why each password needs a
    random salt.
-   [ ] I can explain how password verification works.
-   [ ] I can explain how username normalization prevents duplicate
    accounts.
-   [ ] I can explain what a class, object, `self`, and instance method
    are.
-   [ ] I can explain why JSON needs `to_dict()` and `from_dict()`.
-   [ ] I can explain how the manager coordinates validation, user
    objects, and storage.
-   [ ] I can explain how failed attempts lead to account lockout.
-   [ ] I can explain how the current session is stored.
-   [ ] I can explain why a password change verifies the old password.
-   [ ] I can explain why `getpass` is used instead of normal `input()`
    for passwords.
-   [ ] I can explain how `try/except` and logging protect the CLI
    experience.
-   [ ] I can explain why deleting a secret in a later Git commit does
    not erase history.
-   [ ] I can write a pytest test using `assert`, `pytest.raises()`, and
    `tmp_path`.
-   [ ] I can review tracked files, ignored files, branches, commits,
    and release tags.

## Project completion

You have practised Python fundamentals, object-oriented programming,
exceptions, security basics, file handling, command-line interfaces,
Git, and automated testing by building one connected application.

The most important lesson is the development process: **plan the
responsibilities, build one feature at a time, test each feature, commit
working changes, and document the decisions.**
