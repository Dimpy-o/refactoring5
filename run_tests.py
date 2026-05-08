"""
run_tests.py — запуск усіх тестів без встановлення pytest.
Запуск:  python run_tests.py   (з папки library_app)
"""
import sys
import os

# Додаємо src/ у sys.path — там лежать всі модулі
_SRC = os.path.abspath(os.path.join(os.path.dirname(__file__), "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from repositories.book_repository import BookRepository
from repositories.user_repository import UserRepository
from services.library_service import LibraryService
from models.user import User


def make_service() -> LibraryService:
    return LibraryService(BookRepository(), UserRepository())


def seeded() -> LibraryService:
    s = make_service()
    s.register_user("Alice", "alice@example.com")
    s.add_book("Clean Code", "Robert Martin", "978-0132350884")
    s.add_book("The Pragmatic Programmer", "David Thomas", "978-0135957059")
    return s


_results = []


def ok(name: str) -> None:
    _results.append(("PASSED", name))
    print(f"PASSED  {name}")


def fail(name: str, exc: Exception) -> None:
    _results.append(("FAILED", name))
    print(f"FAILED  {name}  ->  {exc}")


# ── Register User ─────────────────────────────────────────────

def test_register_user_success():
    s = make_service()
    u = s.register_user("Bob", "bob@example.com")
    assert u.user_id == 1 and u.name == "Bob"

def test_register_user_duplicate_email_raises():
    s = make_service()
    s.register_user("Alice", "alice@example.com")
    try:
        s.register_user("Alice2", "alice@example.com")
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "already registered" in str(e)

def test_register_user_empty_name_raises():
    s = make_service()
    try:
        s.register_user("  ", "valid@example.com")
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "name must not be empty" in str(e)

def test_register_user_empty_email_raises():
    s = make_service()
    try:
        s.register_user("Charlie", "")
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "Email" in str(e)


# ── Issue Book ────────────────────────────────────────────────

def test_issue_book_success():
    s = seeded()
    book = s.issue_book(user_id=1, book_id=1)
    assert not book.is_available and book.borrowed_by == 1 and book.borrowed_at is not None

def test_issue_book_updates_user():
    s = seeded()
    s.issue_book(1, 1)
    assert 1 in s._users.get_by_id(1).borrowed_book_ids

def test_issue_already_borrowed_book_raises():
    s = seeded()
    s.issue_book(1, 1)
    try:
        s.issue_book(1, 1)
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "already borrowed" in str(e)

def test_issue_book_nonexistent_user_raises():
    s = seeded()
    try:
        s.issue_book(999, 1)
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "does not exist" in str(e)

def test_issue_book_nonexistent_book_raises():
    s = seeded()
    try:
        s.issue_book(1, 999)
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "does not exist" in str(e)

def test_issue_book_exceeds_borrow_limit_raises():
    s = make_service()
    s.register_user("Dave", "dave@example.com")
    for i in range(4):
        s.add_book(f"Book {i}", "Author", f"ISBN-{i}")
    for book_id in range(1, 4):
        s.issue_book(1, book_id)
    try:
        s.issue_book(1, 4)
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "maximum borrow limit" in str(e)


# ── Return Book ───────────────────────────────────────────────

def test_return_book_success():
    s = seeded()
    s.issue_book(1, 1)
    book = s.return_book(1, 1)
    assert book.is_available and book.borrowed_by is None

def test_return_book_updates_user():
    s = seeded()
    s.issue_book(1, 1)
    s.return_book(1, 1)
    assert 1 not in s._users.get_by_id(1).borrowed_book_ids

def test_return_book_not_borrowed_raises():
    s = seeded()
    try:
        s.return_book(1, 1)
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "not currently borrowed" in str(e)

def test_return_book_wrong_user_raises():
    s = seeded()
    s.register_user("Bob", "bob@example.com")
    s.issue_book(1, 1)
    try:
        s.return_book(2, 1)
        raise AssertionError("Expected ValueError")
    except ValueError as e:
        assert "not currently borrowed" in str(e)


# ── Search Books ──────────────────────────────────────────────

def test_find_books_by_title_found():
    s = seeded()
    results = s.find_books_by_title("Clean")
    assert len(results) == 1 and results[0].title == "Clean Code"

def test_find_books_by_title_case_insensitive():
    s = seeded()
    assert len(s.find_books_by_title("clean code")) == 1

def test_find_books_by_title_not_found():
    s = seeded()
    assert s.find_books_by_title("NonExistent") == []

def test_find_books_by_author_found():
    s = seeded()
    assert len(s.find_books_by_author("Martin")) == 1

def test_find_books_empty_query_raises():
    s = seeded()
    try:
        s.find_books_by_title("   ")
        raise AssertionError("Expected ValueError")
    except ValueError:
        pass


# ── Runner ────────────────────────────────────────────────────

TESTS = [
    test_register_user_success,
    test_register_user_duplicate_email_raises,
    test_register_user_empty_name_raises,
    test_register_user_empty_email_raises,
    test_issue_book_success,
    test_issue_book_updates_user,
    test_issue_already_borrowed_book_raises,
    test_issue_book_nonexistent_user_raises,
    test_issue_book_nonexistent_book_raises,
    test_issue_book_exceeds_borrow_limit_raises,
    test_return_book_success,
    test_return_book_updates_user,
    test_return_book_not_borrowed_raises,
    test_return_book_wrong_user_raises,
    test_find_books_by_title_found,
    test_find_books_by_title_case_insensitive,
    test_find_books_by_title_not_found,
    test_find_books_by_author_found,
    test_find_books_empty_query_raises,
]

if __name__ == "__main__":
    print("=" * 60)
    print("Running Library System Unit Tests")
    print("=" * 60)
    for test_fn in TESTS:
        name = test_fn.__name__
        try:
            test_fn()
            ok(name)
        except Exception as exc:
            fail(name, exc)
    passed = sum(1 for r in _results if r[0] == "PASSED")
    failed = sum(1 for r in _results if r[0] == "FAILED")
    print("=" * 60)
    print(f"{passed} passed, {failed} failed  out of {len(TESTS)} tests")
    print("=" * 60)
