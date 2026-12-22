# Phase 3 file ownership

Every file has one editor. If a change is needed in another member's file,
message that owner instead of editing the file directly.

## Team

- Member A: foundation, shared layout, home page, and book entry.
- Member B: accounts, delivery, demo data, and final documentation assembly.
- Member C: catalogue, book lifecycle, and admin book-list pages.

## Project root and configuration

| File | Owner |
|---|---|
| `manage.py` | A |
| `requirements.txt` | A |
| `.gitignore` | A |
| `OWNERSHIP.md` | A |
| `config/__init__.py` | A |
| `config/settings.py` | A |
| `config/urls.py` | A |
| `config/wsgi.py` | A |
| `config/asgi.py` | A |
| `README_parts/A.txt` | A |
| `README_parts/B.txt` | B |
| `README_parts/C.txt` | C |
| `README.txt` | B |
| `cover page` | B |
| `db.sqlite3` | B, delivery only |

## Accounts app

| File | Owner |
|---|---|
| `accounts/__init__.py` | A |
| `accounts/apps.py` | A |
| `accounts/models.py` | A |
| `accounts/admin.py` | A |
| `accounts/migrations/*` | A |
| `accounts/decorators.py` | A |
| `accounts/utils.py` | A |
| `accounts/forms.py` | B |
| `accounts/views.py` | B |
| `accounts/urls.py` | B |
| `accounts/validators.py` | B |
| `accounts/tests.py` | B |

## Library app

| File | Owner |
|---|---|
| `library/__init__.py` | A |
| `library/apps.py` | A |
| `library/models.py` | A |
| `library/admin.py` | A |
| `library/migrations/*` | A |
| `library/forms.py` | A |
| `library/views_core.py` | A |
| `library/urls_core.py` | A |
| `library/tests/__init__.py` | A |
| `library/tests/test_entry.py` | A |
| `library/search.py` | C |
| `library/views_books.py` | C |
| `library/urls_books.py` | C |
| `library/tests/test_books.py` | C |

## Templates

| File | Owner |
|---|---|
| `templates/base.html` | A |
| `templates/_navbar.html` | A |
| `templates/library/home.html` | A |
| `templates/library/book_form.html` | A |
| `templates/accounts/signup.html` | B |
| `templates/accounts/login.html` | B |
| `templates/library/catalogue.html` | C |
| `templates/library/book_detail.html` | C |
| `templates/library/my_books.html` | C |
| `templates/library/manage_books.html` | C |

## Static files

| File or directory | Owner |
|---|---|
| `static/css/style.css` | A |
| `static/css/home.css` | A |
| `static/css/book_form.css` | A |
| `static/css/authantication.css` | B |
| `static/css/Catalogue.css` | C |
| `static/css/book_details.css` | C |
| `static/css/borrowed_book.css` | C |
| `static/css/admin.css` | C |
| `static/js/validation.js` | A |
| `static/js/book_form.js` | A |
| `static/js/signup.js` | B |
| `static/js/login.js` | B |
| `static/js/admin.js` | C |
| `static/images/*` | A |

## Notes after integration

- `static/js/catalogue.js`, `book_details.js` and `borrowed_book.js` were Phase 2
  scripts that used the retired browser storage. They were deleted: the pages
  now render on the server and need no script except `admin.js` (delete dialog).
- `static/js/validation.js` was extended by A: `initializePasswordMatch` accepts
  optional field names and reports a mismatch with `setCustomValidity`.
  The function names are unchanged.
