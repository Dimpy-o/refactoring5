"""
Unit tests for LibraryService.
Run with:  pytest tests/ -v   (from the library_app folder)
"""
import sys
import os

_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

import pytest

from models.user import User
from repositories.book_repository import BookRepository
from repositories.user_repository import UserRepository
from services.library_service import LibraryService


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def service():
    return LibraryService(
        book_repository=BookRepository(),
        user_repository=UserRepository(),
    )


@pytest.fixture
def seeded_service(service):
    service.register_user("Alice", "alice@example.com")
    service.add_book("Clean Code", "Robert Martin", "978-0132350884")
    service.add_book("The Pragmatic Programmer", "David Thomas", "978-0135957059")
    return service


# ---------------------------------------------------------------------------
# Scenario 4: Register user
# ---------------------------------------------------------------------------

class TestRegisterUser:

    def test_register_user_success(self, service):
        user = service.register_user("Bob", "bob@example.com")
        assert user.user_id == 1
        assert user.name == "Bob"
        assert user.email == "bob@example.com"
        assert user.borrowed_book_ids == []

    def test_register_user_duplicate_email_raises(self, service):
        service.register_user("Alice", "alice@example.com")
        with pytest.raises(ValueError, match="already registered"):
            service.register_user("Alice2", "alice@example.com")

    def test_register_user_empty_name_raises(self, service):
        with pytest.raises(ValueError, match="name must not be empty"):
            service.register_user("  ", "valid@example.com")

    def test_register_user_empty_email_raises(self, service):
        with pytest.raises(ValueError, match="Email address must not be empty"):
            service.register_user("Charlie", "")


# ---------------------------------------------------------------------------
# Scenario 1: Issue a book
# ---------------------------------------------------------------------------

class TestIssueBook:

    def test_issue_book_success(self, seeded_service):
        book = seeded_service.issue_book(user_id=1, book_id=1)
        assert not book.is_available
        assert book.borrowed_by == 1
        assert book.borrowed_at is not None

    def test_issue_book_updates_user(self, seeded_service):
        seeded_service.issue_book(user_id=1, book_id=1)
        user = seeded_service._users.get_by_id(1)
        assert 1 in user.borrowed_book_ids

    def test_issue_already_borrowed_book_raises(self, seeded_service):
        seeded_service.issue_book(user_id=1, book_id=1)
        with pytest.raises(ValueError, match="already borrowed"):
            seeded_service.issue_book(user_id=1, book_id=1)

    def test_issue_book_nonexistent_user_raises(self, seeded_service):
        with pytest.raises(ValueError, match="does not exist"):
            seeded_service.issue_book(user_id=999, book_id=1)

    def test_issue_book_nonexistent_book_raises(self, seeded_service):
        with pytest.raises(ValueError, match="does not exist"):
            seeded_service.issue_book(user_id=1, book_id=999)

    def test_issue_book_exceeds_borrow_limit_raises(self, service):
        service.register_user("Dave", "dave@example.com")
        for i in range(User.MAX_BORROW_LIMIT + 1):
            service.add_book(f"Book {i}", "Author", f"ISBN-{i}")
        for book_id in range(1, User.MAX_BORROW_LIMIT + 1):
            service.issue_book(user_id=1, book_id=book_id)
        with pytest.raises(ValueError, match="maximum borrow limit"):
            service.issue_book(user_id=1, book_id=User.MAX_BORROW_LIMIT + 1)


# ---------------------------------------------------------------------------
# Scenario 2: Return a book
# ---------------------------------------------------------------------------

class TestReturnBook:

    def test_return_book_success(self, seeded_service):
        seeded_service.issue_book(user_id=1, book_id=1)
        book = seeded_service.return_book(user_id=1, book_id=1)
        assert book.is_available
        assert book.borrowed_by is None
        assert book.borrowed_at is None

    def test_return_book_updates_user(self, seeded_service):
        seeded_service.issue_book(user_id=1, book_id=1)
        seeded_service.return_book(user_id=1, book_id=1)
        user = seeded_service._users.get_by_id(1)
        assert 1 not in user.borrowed_book_ids

    def test_return_book_not_borrowed_raises(self, seeded_service):
        with pytest.raises(ValueError, match="not currently borrowed"):
            seeded_service.return_book(user_id=1, book_id=1)

    def test_return_book_wrong_user_raises(self, seeded_service):
        seeded_service.register_user("Bob", "bob@example.com")
        seeded_service.issue_book(user_id=1, book_id=1)
        with pytest.raises(ValueError, match="not currently borrowed"):
            seeded_service.return_book(user_id=2, book_id=1)


# ---------------------------------------------------------------------------
# Scenario 3: Search for books
# ---------------------------------------------------------------------------

class TestSearchBooks:

    def test_find_books_by_title_found(self, seeded_service):
        results = seeded_service.find_books_by_title("Clean")
        assert len(results) == 1
        assert results[0].title == "Clean Code"

    def test_find_books_by_title_case_insensitive(self, seeded_service):
        assert len(seeded_service.find_books_by_title("clean code")) == 1

    def test_find_books_by_title_not_found(self, seeded_service):
        assert seeded_service.find_books_by_title("NonExistent") == []

    def test_find_books_by_author_found(self, seeded_service):
        results = seeded_service.find_books_by_author("Martin")
        assert len(results) == 1
        assert results[0].author == "Robert Martin"

    def test_find_books_empty_query_raises(self, seeded_service):
        with pytest.raises(ValueError, match="must not be empty"):
            seeded_service.find_books_by_title("   ")
