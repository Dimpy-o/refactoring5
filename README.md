# Library Management System — Lab 5

## Business Scenarios

| # | Scenario | Service Method |
|---|----------|---------------|
| 1 | **Issue a Book** | `LibraryService.issue_book(user_id, book_id)` |
| 2 | **Return a Book** | `LibraryService.return_book(user_id, book_id)` |
| 3 | **Search for a Book** | `LibraryService.find_books_by_title/author(query)` |
| 4 | **Register a User** | `LibraryService.register_user(name, email)` |

## Project Structure

```
library_app/
├── src/
│   ├── models/
│   │   ├── book.py          # Book dataclass
│   │   └── user.py          # User dataclass (borrow limit logic)
│   ├── repositories/
│   │   ├── book_repository.py   # CRUD for books (in-memory)
│   │   └── user_repository.py   # CRUD for users (in-memory)
│   ├── services/
│   │   └── library_service.py   # All business logic
│   ├── controllers/
│   │   └── library_controller.py  # CLI entry point (no business logic)
│   └── dto/
│       └── library_dto.py       # Data Transfer Objects
└── tests/
    └── test_library_service.py  # 13 unit tests (pytest syntax)
```

## How to Run Tests

### With pytest (recommended)
```bash
pip install pytest
pytest tests/ -v
```

### Without external dependencies (built-in Python)
```bash
python3 run_tests.py
```

### Sample output
```
PASSED  test_register_user_success
PASSED  test_register_user_duplicate_email_raises
PASSED  test_register_user_empty_name_raises
PASSED  test_register_user_empty_email_raises
PASSED  test_issue_book_success
PASSED  test_issue_already_borrowed_book_raises
PASSED  test_issue_book_nonexistent_user_raises
PASSED  test_return_book_success
PASSED  test_return_book_not_borrowed_raises
PASSED  test_find_books_by_title_found
PASSED  test_find_books_by_author_found
PASSED  test_find_books_empty_query_raises
PASSED  test_issue_book_exceeds_borrow_limit

========== 13 passed, 0 failed ==========
```

## Test Coverage Summary

| Scenario | Positive Tests | Negative Tests |
|----------|---------------|----------------|
| Register User | 1 | 3 (duplicate email, empty name, empty email) |
| Issue Book | 2 | 4 (already borrowed, no user, no book, borrow limit) |
| Return Book | 2 | 1 (not borrowed / wrong user) |
| Search Book | 3 | 1 (empty query) |
