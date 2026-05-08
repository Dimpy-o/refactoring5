"""Data Transfer Objects for the library system."""
from dataclasses import dataclass


@dataclass
class BorrowBookDTO:
    """DTO for borrowing a book."""

    user_id: int
    book_id: int


@dataclass
class ReturnBookDTO:
    """DTO for returning a book."""

    user_id: int
    book_id: int


@dataclass
class RegisterUserDTO:
    """DTO for registering a new user."""

    name: str
    email: str


@dataclass
class SearchBookDTO:
    """DTO for searching books."""

    query: str
    search_by: str = "title"  # "title" or "author"
