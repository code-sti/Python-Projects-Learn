# Python Login System

A command-line authentication application built with Python. It supports user registration, login, logout, password changes, password hashing, and account lockout.

## Features

- Register with a unique username and a strong password.
- Log in using username and password.
- Change password after successful login.
- Log out of the current session.
- Lock an account after three incorrect password attempts.
- Store user information in a JSON file.
- Hide password input in the terminal.
- Validate usernames and passwords.
- Automated tests using pytest.

## Requirements

- Python 3
- pip

## Installation

Clone the repository:

```bash
git clone <your-repository-url>
cd login-system
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python main.py
```

Follow the terminal menu to register, log in, change your password, or log out.

## Run automated tests

```bash
python -m pytest -v
```

Tests use temporary directories, so they do not modify the application's real user data.

## Security decisions

### Password hashing

Passwords are hashed using PBKDF2-HMAC with SHA-256 and a randomly generated salt.

The original plaintext password is never stored in the users JSON file.

### Unique salt

A new random salt is generated for each password hash. This means that the same password can produce different stored hashes.

### Password validation

Passwords must satisfy the application's length and character requirements and must not contain the username.

### Account lockout

An account is locked after three incorrect password attempts.

### Generic login errors

Unknown usernames and incorrect passwords return the same generic error message to reduce username enumeration.

### Hidden password input

The application uses Python's `getpass` module to prevent passwords from being echoed in the terminal.

### File protection

Local user data and application logs are excluded from Git using `.gitignore`.

## Known limitations

- User sessions are stored in memory and end when the application exits.
- User accounts are stored in a local JSON file, not a production database.
- Account lockout requires a separate recovery or administrative unlock process.
- This is a learning project and has not undergone a full security audit.
- The application is not designed for concurrent multi-user production use.

## Project structure

```text
login-system/
├── main.py
├── manager.py
├── security.py
├── storage.py
├── user.py
├── auth_errors.py
├── data/
├── tests/
│   └── test_auth.py
├── requirements.txt
├── .gitignore
└── README.md
```

If your `User` class is in `models.py`, replace `user.py` in this structure with `models.py`.

## Learning objectives

This project demonstrates:

- Python functions and modules
- Object-oriented programming
- Encapsulation
- Custom exceptions
- Password hashing
- JSON file handling
- Git branching and history
- Automated testing with pytest