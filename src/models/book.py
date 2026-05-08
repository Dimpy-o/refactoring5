"""Book model."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Book:
    """Represents a book in the library system."""

    book_id: int
    title: str
    author: str
    isbn: str
    is_available: bool = True
    borrowed_by: Optional[int] = None
    borrowed_at: Optional[datetime] = None

    def __repr__(self) -> str:
        status = "available" if self.is_available else f"borrowed by user {self.borrowed_by}"
        return f"Book(id={self.book_id}, title='{self.title}', author='{self.author}', {status})"
