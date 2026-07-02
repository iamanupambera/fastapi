from app.models.user import User


class UserRepository:
    """In-memory storage for User objects using a dict keyed by user id."""

    def __init__(self):
        self._store: dict[str, User] = {}

    def get_all(self) -> list[User]:
        return list(self._store.values())

    def get_by_id(self, user_id: str) -> User | None:
        return self._store.get(user_id)

    def get_by_username(self, username: str) -> User | None:
        for user in self._store.values():
            if user.username == username:
                return user
        return None

    def get_by_email(self, email: str) -> User | None:
        for user in self._store.values():
            if user.email == email:
                return user
        return None

    def create(self, user: User) -> User:
        self._store[user.id] = user
        return user

    def update(self, user_id: str, data: dict) -> User | None:
        user = self._store.get(user_id)
        if user is None:
            return None
        for key, value in data.items():
            if value is not None:
                setattr(user, key, value)
        return user

    def delete(self, user_id: str) -> bool:
        if user_id in self._store:
            del self._store[user_id]
            return True
        return False
