"""Library service — implements all core business scenarios."""
from datetime import datetime, timezone
from typing import List

from models.book import Book
from models.user import User
from repositories.book_repository import BookRepository
from repositories.user_repository import UserRepository


class LibraryService:
    """
    Implements the library's core business logic:
      - issuing books to users
      - returning books
      - searching the catalogue
      - registering new users
    """

    def __init__(
        self,
        book_repository: BookRepository,
        user_repository: UserRepository,
    ) -> None:
        self._books = book_repository
        self._users = user_repository

    # ------------------------------------------------------------------
    # Scenario 1: Issue a book
    # ------------------------------------------------------------------

    def issue_book(self, user_id: int, book_id: int) -> Book:
        """
        Lend a book to a user.

        Business rules:
          - The user must exist.
          - The book must exist.
          - The book must be available (not already lent out).
          - The user must not have reached their borrow limit.
        """
        user = self._users.get_by_id(user_id)
        if user is None:
            raise ValueError(f"User with id={user_id} does not exist.")

        book = self._books.get_by_id(book_id)
        if book is None:
            raise ValueError(f"Book with id={book_id} does not exist.")

        if not book.is_available:
            raise ValueError(
                f"Book '{book.title}' is already borrowed by user {book.borrowed_by}."
            )

        if not user.can_borrow():
            raise ValueError(
                f"User '{user.name}' has reached the maximum borrow limit "
                f"({user.MAX_BORROW_LIMIT} books)."
            )

        book.is_available = False
        book.borrowed_by = user_id
        book.borrowed_at = datetime.now(timezone.utc)
        user.borrowed_book_ids.append(book_id)

        self._books.save(book)
        self._users.save(user)
        return book

    # ------------------------------------------------------------------
    # Scenario 2: Return a book
    # ------------------------------------------------------------------

    def return_book(self, user_id: int, book_id: int) -> Book:
        """
        Accept a book returned by a user.

        Business rules:
          - The user must exist.
          - The book must exist.
          - The book must currently be borrowed by the specified user.
        """
        user = self._users.get_by_id(user_id)
        if user is None:
            raise ValueError(f"User with id={user_id} does not exist.")

        book = self._books.get_by_id(book_id)
        if book is None:
            raise ValueError(f"Book with id={book_id} does not exist.")

        if book.is_available or book.borrowed_by != user_id:
            raise ValueError(
                f"Book '{book.title}' is not currently borrowed by user '{user.name}'."
            )

        book.is_available = True
        book.borrowed_by = None
        book.borrowed_at = None
        user.borrowed_book_ids.remove(book_id)

        self._books.save(book)
        self._users.save(user)
        return book

    # ------------------------------------------------------------------
    # Scenario 3: Search for a book
    # ------------------------------------------------------------------

    def find_books_by_title(self, query: str) -> List[Book]:
        """Return all books whose title contains the query (case-insensitive)."""
        if not query or not query.strip():
            raise ValueError("Search query must not be empty.")
        return self._books.find_by_title(query.strip())

    def find_books_by_author(self, query: str) -> List[Book]:
        """Return all books whose author name contains the query (case-insensitive)."""
        if not query or not query.strip():
            raise ValueError("Search query must not be empty.")
        return self._books.find_by_author(query.strip())

    # ------------------------------------------------------------------
    # Scenario 4: Register a user
    # ------------------------------------------------------------------

    def register_user(self, name: str, email: str) -> User:
        """
        Register a new library user.

        Business rules:
          - Name must not be empty.
          - Email must not be empty and must be unique.
        """
        if not name or not name.strip():
            raise ValueError("User name must not be empty.")
        if not email or not email.strip():
            raise ValueError("Email address must not be empty.")

        existing = self._users.get_by_email(email.strip())
        if existing is not None:
            raise ValueError(f"A user with email '{email}' is already registered.")

        return self._users.add(name.strip(), email.strip())

    # ------------------------------------------------------------------
    # Helper
    # ------------------------------------------------------------------

    def add_book(self, title: str, author: str, isbn: str) -> Book:
        """Add a new book to the library catalogue."""
        return self._books.add(title, author, isbn)
