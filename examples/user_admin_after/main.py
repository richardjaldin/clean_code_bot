from user import User

def main():
    """Demonstrates the User class's functionality."""
    user = User("john_doe", "johndoe@example.com", "password123")
    print(user.validate_credentials("john_doe", "password123"))  # True
    user.update_password("new_password")
    print(user.validate_credentials("john_doe", "new_password"))  # True

if __name__ == "__main__":
    main()
