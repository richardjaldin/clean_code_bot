class User:
    """Represents a user with attributes and methods for authentication."""

    def __init__(self, username, email, password):
        """Initializes a User object with username, email, and password."""
        self.username = username
        self.email = email
        self.password = self._hash_password(password)

    def _hash_password(self, password):
        """Hashes the password using a secure algorithm."""
        import hashlib
        return hashlib.sha256(password.encode()).hexdigest()

    def validate_credentials(self, username, password):
        """Checks if the provided username and password match the stored credentials."""
        return self.username == username and self.password == self._hash_password(password)

    def update_password(self, new_password):
        """Updates the user's password."""
        self.password = self._hash_password(new_password)
