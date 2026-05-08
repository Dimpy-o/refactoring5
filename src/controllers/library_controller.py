"""Library controller — CLI interface, delegates all logic to LibraryService."""
from services.library_service import LibraryService


class LibraryController:
    """
    Command-line controller for the library system.
    Contains NO business logic — all decisions are delegated to LibraryService.
    """

    def __init__(self, service: LibraryService) -> None:
        self._service = service

    def handle_register_user(self, name: str, email: str) -> None:
        try:
            user = self._service.register_user(name, email)
            print(f"[OK] Registered: {user}")
        except ValueError as exc:
            print(f"[ERROR] {exc}")

    def handle_add_book(self, title: str, author: str, isbn: str) -> None:
        book = self._service.add_book(title, author, isbn)
        print(f"[OK] Book added: {book}")

    def handle_issue_book(self, user_id: int, book_id: int) -> None:
        try:
            book = self._service.issue_book(user_id, book_id)
            print(f"[OK] Issued: {book}")
        except ValueError as exc:
            print(f"[ERROR] {exc}")

    def handle_return_book(self, user_id: int, book_id: int) -> None:
        try:
            book = self._service.return_book(user_id, book_id)
            print(f"[OK] Returned: {book}")
        except ValueError as exc:
            print(f"[ERROR] {exc}")

    def handle_search_by_title(self, query: str) -> None:
        try:
            results = self._service.find_books_by_title(query)
            if results:
                for book in results:
                    print(f"  {book}")
            else:
                print(f"[INFO] No books found for title query '{query}'.")
        except ValueError as exc:
            print(f"[ERROR] {exc}")

    def handle_search_by_author(self, query: str) -> None:
        try:
            results = self._service.find_books_by_author(query)
            if results:
                for book in results:
                    print(f"  {book}")
            else:
                print(f"[INFO] No books found for author query '{query}'.")
        except ValueError as exc:
            print(f"[ERROR] {exc}")
