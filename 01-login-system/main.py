import getpass
import logging

from manager import AuthManager
from exceptions import AuthError

MAX_PASSWORD_LENGTH = 128

def get_password(prompt):
    password = getpass.getpass(prompt)

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            f"Password cannot exceed {MAX_PASSWORD_LENGTH} characters."
        )

    return password

def register_user(manager):
    print("\n--- Register ---")

    username = input("Choose a username: ").strip()
    password = get_password("Choose a password: ")

    manager.register(username, password)

    print(f"Registration successful! Welcome, {username}.")

def login_user(manager):
    print("\n--- Login ---")

    username = input("Username: ").strip()
    password = get_password("Password: ")

    logged_in_username = manager.login(username, password)

    print(f"Login successful! Welcome, {logged_in_username}.")

def change_user_password(manager):
    print("\n--- Change Password ---")

    old_password = get_password("Current password: ")
    new_password = get_password("New password: ")

    manager.change_password(old_password, new_password)

    print("Password changed successfully!")

def logout_user(manager):
    manager.logout()

    print("You have been logged out.")

def show_menu(manager):
    print("\n========== LOGIN SYSTEM ==========")

    if manager.current_user:
        print(f"Logged in as: {manager.current_user}")
    else:
        print("Not logged in")

    print("----------------------------------")
    print("1. Register")
    print("2. Login")
    print("3. Change password")
    print("4. Logout")
    print("5. Exit")
    print("----------------------------------")

    return input("Choose an option (1-5): ").strip()


def main():
    manager = AuthManager()

    while True:
            choice = show_menu(manager)

            try:
                if choice == "1":
                    register_user(manager)

                elif choice == "2":
                    login_user(manager)

                elif choice == "3":
                    change_user_password(manager)

                elif choice == "4":
                    logout_user(manager)

                elif choice == "5":
                    print("Thank you for using the Login System!")
                    break

                else:
                    print("Invalid option. Please choose between 1 and 5.")

            except AuthError as error:
                print(f"Error: {error}")

            except ValueError as error:
                print(f"Input error: {error}")

            except Exception:
                logging.exception("Unexpected error in the login system.")
                print("Something went wrong. Please try again.")

if __name__ == "__main__":

    logging.basicConfig(
        filename="app.log",
        level=logging.ERROR,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    try:
        main()

    except KeyboardInterrupt:
        print("\nApplication closed safely. Goodbye!")

    except Exception:
        logging.exception("Unexpected application startup error.")
        print("\nSomething went wrong. Please try again.")
