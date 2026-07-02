class User:
    """In-memory user domain model."""

    def __init__(self, id: str, username: str, email: str, full_name: str | None = None):
        self.id = id
        self.username = username
        self.email = email
        self.full_name = full_name

    def __repr__(self):
        return f"<User(id='{self.id}', username='{self.username}', email='{self.email}')>"

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
        }
