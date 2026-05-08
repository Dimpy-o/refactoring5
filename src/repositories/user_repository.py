"""User repository — handles all data access for users."""
from typing import Dict, List, Optional

from models.user import User


class UserRepository:
    """In-memory repository for user entities."""

    def __init__(self) -> None:
        self._users: Dict[int, User] = {}
        self._next_id: int = 1

    def add(self, name: str, email: str) -> User:
        """Persist a new user and return it."""
        user = User(user_id=self._next_id, name=name, email=email)
        self._users[self._next_id] = user
        self._next_id += 1
        return user

    def get_by_id(self, user_id: int) -> Optional[User]:
        """Return a user by ID, or None if not found."""
        return self._users.get(user_id)

    def get_by_email(self, email: str) -> Optional[User]:
        """Return a user by email address, or None if not found."""
        return next((u for u in self._users.values() if u.email == email), None)

    def save(self, user: User) -> User:
        """Persist an updated user object."""
        self._users[user.user_id] = user
        return user

    def get_all(self) -> List[User]:
        """Return all users in the repository."""
        return list(self._users.values())
