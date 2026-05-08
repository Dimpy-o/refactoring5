"""User model."""
from dataclasses import dataclass, field
from typing import List


@dataclass
class User:
    """Represents a library user."""

    user_id: int
    name: str
    email: str
    borrowed_book_ids: List[int] = field(default_factory=list)

    MAX_BORROW_LIMIT: int = 3

    def can_borrow(self) -> bool:
        """Check if the user can borrow more books."""
        return len(self.borrowed_book_ids) < self.MAX_BORROW_LIMIT

    def __repr__(self) -> str:
        return f"User(id={self.user_id}, name='{self.name}', borrowed={self.borrowed_book_ids})"
