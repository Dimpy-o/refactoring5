"""Book repository — handles all data access for books."""
from typing import Dict, List, Optional

from models.book import Book


class BookRepository:
    """In-memory repository for book entities."""

    def __init__(self) -> None:
        self._books: Dict[int, Book] = {}
        self._next_id: int = 1

    def add(self, title: str, author: str, isbn: str) -> Book:
        """Persist a new book and return it."""
        book = Book(
            book_id=self._next_id,
            title=title,
            author=author,
            isbn=isbn,
        )
        self._books[self._next_id] = book
        self._next_id += 1
        return book

    def get_by_id(self, book_id: int) -> Optional[Book]:
        """Return a book by its ID, or None if not found."""
        return self._books.get(book_id)

    def find_by_title(self, query: str) -> List[Book]:
        """Return all books whose title contains the query (case-insensitive)."""
        q = query.lower()
        return [b for b in self._books.values() if q in b.title.lower()]

    def find_by_author(self, query: str) -> List[Book]:
        """Return all books whose author name contains the query (case-insensitive)."""
        q = query.lower()
        return [b for b in self._books.values() if q in b.author.lower()]

    def save(self, book: Book) -> Book:
        """Persist an updated book object."""
        self._books[book.book_id] = book
        return book

    def get_all(self) -> List[Book]:
        """Return all books in the repository."""
        return list(self._books.values())
