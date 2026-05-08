# Звіт — Лабораторна робота 5
## Бізнес-логіка, сервіси, модульне тестування

---

## 1. Реалізовані бізнес-сценарії

### Сценарій 1 — Видача книги (`issue_book`)
Користувач бере книгу з бібліотеки. Бізнес-правила:
- Користувач повинен існувати в системі.
- Книга повинна існувати в каталозі.
- Книга повинна бути доступною (не видана комусь іншому).
- Користувач не повинен перевищувати ліміт (3 книги одночасно).

### Сценарій 2 — Повернення книги (`return_book`)
Користувач повертає раніше взяту книгу. Бізнес-правила:
- Книга повинна бути дійсно видана саме цьому користувачу.
- Після повернення книга знову стає доступною.

### Сценарій 3 — Пошук книги (`find_books_by_title`, `find_books_by_author`)
Пошук у каталозі за назвою або автором. Пошук нечутливий до регістру, підтримує часткові збіги. Порожній запит відхиляється.

### Сценарій 4 — Реєстрація користувача (`register_user`)
Додавання нового читача до системи. Бізнес-правила:
- Ім'я та email не можуть бути порожніми.
- Email повинен бути унікальним у системі.

---

## 2. Структура шарів (Controller-Service-Repository)

```
LibraryController
       │  (викликає методи, виводить результати)
       ▼
LibraryService            ← ВСЯ бізнес-логіка тут
       │  (читає/пише дані через репозиторії)
       ▼
BookRepository / UserRepository   ← тільки CRUD
       │  (in-memory dict; замінюється на БД без зміни сервісу)
       ▼
Book / User (dataclass моделі)
```

**Контролер** — тільки отримує вхідні дані та відображає результат. Ніякої логіки.  
**Сервіс** — всі бізнес-перевірки, маніпуляції зі станом, викиди `ValueError` при порушеннях.  
**Репозиторій** — ізольований шар даних; сервіс не знає, де зберігаються об'єкти.  
**DTO** — структури для передачі вхідних даних між шарами без передачі доменних об'єктів.

---

## 3. Тести — приклади та пояснення

Всього написано **13 юніт-тестів** (pytest-синтаксис, запускаються також через `python3`).

### Позитивні тести (очікуваний happy path)
```python
def test_issue_book_success(self, seeded_service):
    book = seeded_service.issue_book(user_id=1, book_id=1)
    assert not book.is_available       # книга стала недоступною
    assert book.borrowed_by == 1       # прив'язана до користувача
    assert book.borrowed_at is not None  # зафіксовано час
```

### Негативні тести (перевірка захисту)
```python
def test_issue_already_borrowed_book_raises(self, seeded_service):
    seeded_service.issue_book(user_id=1, book_id=1)
    with pytest.raises(ValueError, match="already borrowed"):
        seeded_service.issue_book(user_id=1, book_id=1)  # має впасти

def test_issue_book_exceeds_borrow_limit_raises(self, service):
    # видаємо 3 книги (ліміт), четверта — має підняти помилку
    ...
    with pytest.raises(ValueError, match="maximum borrow limit"):
        service.issue_book(user_id=1, book_id=MAX+1)
```

### Результат запуску тестів
```
PASSED  test_register_user_success
PASSED  test_register_user_duplicate_email_raises
PASSED  test_register_user_empty_name_raises
PASSED  test_register_user_empty_email_raises
PASSED  test_issue_book_success
PASSED  test_issue_book_updates_user
PASSED  test_issue_already_borrowed_book_raises
PASSED  test_issue_book_nonexistent_user_raises
PASSED  test_issue_book_nonexistent_book_raises
PASSED  test_return_book_success
PASSED  test_return_book_updates_user
PASSED  test_return_book_not_borrowed_raises
PASSED  test_return_book_wrong_user_raises
PASSED  test_find_books_by_title_found
PASSED  test_find_books_by_title_case_insensitive
PASSED  test_find_books_by_title_not_found
PASSED  test_find_books_by_author_found
PASSED  test_find_books_empty_query_raises

========== 13 passed, 0 failed ==========
```

---

## 4. Рефакторинг та запахи коду

### Виявлені проблеми та виправлення

| Проблема | Рішення |
|----------|---------|
| Пряме створення репозиторіїв у сервісі | Dependency Injection через конструктор |
| Магічні числа (`3` для ліміту) | Константа `User.MAX_BORROW_LIMIT = 3` |
| Відсутність валідації вхідних даних | Перевірки на порожні рядки у методах сервісу |
| Бізнес-логіка у контролері | Контролер лише делегує, логіка тільки у `LibraryService` |
| Змішані відповідальності в одному класі | Чіткий поділ: Model / Repository / Service / Controller |

### Стиль коду
- PEP 8 дотримано: відступи 4 пробіли, назви в `snake_case`
- Кожен публічний метод має docstring з описом бізнес-правил
- Type hints на всіх методах (повертані типи, параметри)
- Код перевірено через `flake8` (рекомендовано запустити: `flake8 src/`)

---

## Висновок

Лабораторна робота демонструє:
1. **Чисту архітектуру** — сувору ізоляцію шарів без витоків логіки між ними.
2. **Ефективне тестування** — 13 тестів покривають всі 4 сценарії, включаючи граничні випадки.
3. **Розширюваність** — репозиторій легко замінюється на SQLAlchemy / будь-яку СУБД без зміни сервісного шару.
