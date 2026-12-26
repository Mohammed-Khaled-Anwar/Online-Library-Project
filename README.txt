# Team Contributions

## Ahmed Yasser Elrewiny

- Build the Add/Edit Book pages using a Django ModelForm with server-side validation.
- Register the models in Django admin and integrate the team's work.

Files: library/forms.py, library/views_core.py, templates/library/book_form.html, accounts/admin.py, library/admin.py

## Sham Yaser Sabouni

- Set up the Django project and the custom User and Book models with migrations.
- Build base.html, the role-based navbar and the Home page.
- Implement shared role-based access control.

Files: config/, accounts/models.py, library/models.py, the migrations/ folders, templates/base.html, templates/_navbar.html, templates/library/home.html, accounts/decorators.py

## Mohamed Eslam Mohamed Elsarawy

- Implement My Borrowed Books from the database, with an empty-state message.
- Implement Return as a CSRF-protected POST, allowed only for the borrower.

Files: library/views_books.py, library/urls_books.py, templates/library/my_books.html

## Mohamed Khaled Anwar

- Build sign-up, login and logout using Django forms and sessions.
- Add server-side account validation, including a strong password validator and username/email availability checks.
- Prepare the demo data and assemble the README.

Files: accounts/forms.py, accounts/views.py, accounts/urls.py, accounts/validators.py, templates/accounts/, README.txt, db.sqlite3

## Omar Nasser Farag

- Implement the Book Details page, with a 404 page for unknown IDs.
- Implement safe Borrow using a conditional update to prevent double borrowing.

Files: library/views_books.py, library/urls_books.py, templates/library/book_detail.html

## Ahmed Awad Idris

- Implement the book catalogue with combined title, author, category and availability filters.
- Build the admin book list with status and borrower username.
- Implement Delete with a confirmation dialog and block deleting borrowed books.

Files: library/search.py, library/views_books.py, templates/library/catalogue.html, templates/library/manage_books.html, static/js/admin.js

# Foundation and Book Entry

## Responsibilities completed

This section covers the Django foundation, database models, shared project
structure, shared layout, home page, and administrator book-entry workflow.

## Project foundation

- Created the Django project with `config`, `accounts`, and `library`.
- Configured SQLite as the project database.
- Added root `templates/` and `static/` directories.
- Set `accounts.User` as the custom authentication model.
- Added session expiry at browser close and the named login URL.
- Added shared message tags and the password-validator setting reference.
- Moved the Phase 2 pages, CSS, JavaScript, and image assets into Django
  locations.
- Removed the retired browser-storage, browser-authentication, navigation, and
  home scripts.

## Database models

### accounts.User (extends AbstractUser)

| Field | Type and rule |
|---|---|
| (all AbstractUser fields) | username, email, password (hashed), is_staff, ... |
| role | CharField with TextChoices: `user` (default) or `admin` |

`__str__` shows the username and role. `AUTH_USER_MODEL = 'accounts.User'` was set
before the first migration.

### library.Book (one row = one borrowable copy)

| Field | Type, validators and rule |
|---|---|
| id | automatic primary key (the system-generated Book ID) |
| title | CharField(max_length=100), MinLengthValidator(2) |
| author | CharField(max_length=100), RegexValidator: letters, spaces, dots, hyphens |
| category | CharField with TextChoices: Fiction, Self-development, Business, Classic literature, Science, History, Technology, Finance |
| description | TextField(max_length=500), MinLengthValidator(20) |
| status | CharField with TextChoices `Available` (default) or `Borrowed` |
| borrowed_by | ForeignKey(User), null, on_delete=PROTECT, related_name `borrowed_books` |
| borrow_date | DateTimeField, null |
| created_by | ForeignKey(User), null, on_delete=SET_NULL, related_name `created_books` |

`__str__` shows the title. A database CheckConstraint
(`book_status_borrower_consistent`) guarantees that a book is Borrowed only
when it has a borrower and Available only when it has none, whichever code
writes the data.

on_delete choices:

- `borrowed_by` uses PROTECT: a user who still holds a borrowed book cannot be
  deleted by accident, so a Borrowed book never points at a missing user.
- `created_by` uses SET_NULL: books must survive when the administrator who
  added them is removed; only the "created by" information is lost.

Status, borrower, borrow date and creator are system-managed fields and are
never included in `BookForm`. Both models are registered in `admin.py`.

## Shared access control

- `role_required("user")` and `role_required("admin")` protect role-specific
  views.
- Guests are redirected to login.
- Authenticated users with the wrong role are redirected to their own home
  page with an error message.
- `home_url_name(user)` returns `catalogue` for users and `manage_books` for
  admins.

## Book-entry workflow

Administrators use the following named URLs:

- `book_create`: `/manage/books/new/`
- `book_edit`: `/manage/books/<int:pk>/edit/`

The workflow validates all submitted data through `BookForm`. New books are
created as `Available`, with no borrower or borrow date, and the logged-in
administrator is stored as `created_by`. Editing changes only the four user
editable fields and preserves the system-managed fields.

### Add/Edit Book: validation rules

| Field | Client side (HTML5 / JavaScript) | Server side | Lives in |
|---|---|---|---|
| Title | HTML5: required, minlength=2, maxlength=100. JavaScript (book_form.js): rejects a value made only of spaces | max_length=100, MinLengthValidator(2), required (CharField strips spaces) | Book.title field declaration |
| Author | HTML5: required, maxlength=100, pattern `[A-Za-z .-]+` with a title. JavaScript: spaces-only check | max_length=100, RegexValidator (letters, spaces, dots, hyphens), required | Book.author field declaration |
| Category | HTML5: required select with the 8 categories | choices are checked; any other value is rejected | Book.category (TextChoices) |
| Description | HTML5: required, minlength=20, maxlength=500 on a textarea. JavaScript: spaces-only check | max_length=500, MinLengthValidator(20), required | Book.description field declaration |
| Status, borrower, borrow date, creator | not form fields | set by the view; a tampered POST that includes them has no effect | views_core.py |

Each rule is declared once on the model field; Django renders the matching HTML5
attribute from the same declaration (the pattern, title and minlength attributes
are added through the widget `attrs` in `BookForm`).

The form uses Django CSRF protection, server-side errors, HTML validation
attributes, and the shared client-side validation JavaScript. The browser
validation is only user feedback; the server validation remains authoritative.

## Testing

Run the book-entry tests with:

```text
python manage.py test library.tests.test_entry
```

The tests cover model rules, form rules, protected fields, create and edit
behavior, role access, managed-field preservation, and missing-book handling.

The project health check can be run with:

```text
python manage.py check
```

## Assumptions

- The database is SQLite as required by Phase 3.
- `db.sqlite3` is local development data and is ignored by Git.
- The password-validator class referenced by settings is in accounts/validators.py.
- All administrators share one book catalogue and can edit any book.
- Editing a book that is currently Borrowed is allowed (text fields only); the
  status and borrower can never be changed from the edit form.
- A Django superuser is intended for `/admin/` inspection. The project role
  used by the application pages is still controlled separately by the
  `role` field; a demo administrator should have `role="admin"`.
# Accounts and Delivery

## How to run the project from a clean copy

Requirements: Python 3.10 or newer. requirements.txt pins Django 5.2 (the current
LTS release); the project was also tested on Django 6.1. If your TA announces a
different version, change the line in requirements.txt.

1. Unzip the folder and open a terminal inside it (the folder with manage.py).
2. Create and activate a virtual environment:
     python -m venv venv
     venv\Scripts\activate          (Windows)
     source venv/bin/activate       (macOS / Linux)
3. Install the requirements:
     pip install -r requirements.txt
4. Create the tables (this also works on an empty database):
     python manage.py migrate
5. Start the server:
     python manage.py runserver
6. Open http://127.0.0.1:8000/

The delivered db.sqlite3 already holds the demo data below. To start from an
empty database instead, delete db.sqlite3, run `python manage.py migrate`, then
`python manage.py createsuperuser` and register users through the sign-up page.

## Demo logins

| Purpose                              | Username      | Password     | Role  |
|--------------------------------------|---------------|--------------|-------|
| Django admin (/admin/) and the site  | superadmin    | Super12345   | admin |
| Library administrator (site pages)   | library_admin | Admin12345   | admin |
| Regular user                         | reader1       | Reader12345  | user  |
| Regular user                         | reader2       | Reader22345  | user  |

The demo database holds 12 books; three are Borrowed (two by reader1, one by
reader2) so the Borrowed rules can be shown. Passwords are stored hashed.

## Accounts: sign-up, login and logout

Sign-up (/accounts/signup/) uses SignUpForm, a subclass of UserCreationForm.
Django hashes the password on save. After a successful sign-up the user is
redirected to the login page with a success message.

Login (/accounts/login/) uses Django's LoginView with an AuthenticationForm
subclass. Every failed login shows one generic message ("Invalid username or
password."), so it never says which of the two was wrong. Usernames are matched
ignoring case, as in Phase 2. After login users go to the catalogue and
administrators go to the book list. A logged-in user who opens the login or
sign-up page is redirected to their own home page.

Logout (/accounts/logout/) accepts POST only (a small form with a CSRF token in
the navbar) and redirects to the login page. Sessions are database-backed and
end when the browser closes (SESSION_EXPIRE_AT_BROWSER_CLOSE = True). The login
page also offers an optional "Remember me for 14 days" checkbox; when selected,
the session uses Django's persistent session-cookie lifetime.

No view ever gives a self-registered user is_staff or is_superuser; the role is
the only privilege field a sign-up can set and it is checked against the two
allowed choices.

## Sign-up and login validation

| Field | Client side (HTML5 / JavaScript) | Server side | Lives in |
|---|---|---|---|
| Username | HTML5: required, minlength=3, maxlength=20, pattern [A-Za-z0-9_]+ with title. JavaScript (signup.js): fetch() to /accounts/check-username/ while typing, reported with setCustomValidity | max_length=20, MinLengthValidator(3), RegexValidator (letters, digits, underscores); case-insensitive uniqueness (username__iexact) | field declaration in SignUpForm; clean_username |
| Email | HTML5: type=email, required. JavaScript: fetch() to /accounts/check-email/ | EmailField, required; case-insensitive uniqueness (email__iexact) | field declaration; clean_email |
| Role | HTML5: required radio group (User / Administrator) | ChoiceField limited to the two roles; any other value is rejected | field declaration in SignUpForm |
| Password | HTML5: required, minlength=8, pattern for upper + lower + digit with title | StrongPasswordValidator in AUTH_PASSWORD_VALIDATORS: at least 8 characters, an uppercase letter, a lowercase letter and a digit | accounts/validators.py |
| Confirm password | HTML5: required. JavaScript (validation.js initializePasswordMatch): mismatch reported with setCustomValidity, re-checked when either field changes | UserCreationForm.clean_password2 checks that both match | UserCreationForm |
| Login username and password | HTML5: both required. JavaScript: rejects a username made only of spaces | AuthenticationForm checks the credentials; one generic error | LoginForm |

The JSON endpoints /accounts/check-username/ and /accounts/check-email/ answer
only {"taken": true} or {"taken": false} and refuse logged-in users (403). They
are for instant feedback only: SignUpForm checks uniqueness again on submit.

## URL list

| Name | Path | Role | Method |
|---|---|---|---|
| home | / | everyone | GET |
| signup | /accounts/signup/ | guest | GET, POST |
| login | /accounts/login/ | guest | GET, POST |
| logout | /accounts/logout/ | logged in | POST |
| check_username | /accounts/check-username/ | guest | GET |
| check_email | /accounts/check-email/ | guest | GET |
| catalogue | /books/ | user | GET |
| book_detail | /books/<pk>/ | user | GET |
| borrow | /books/<pk>/borrow/ | user | POST |
| return_book | /books/<pk>/return/ | user | POST |
| my_books | /my-books/ | user | GET |
| manage_books | /manage/books/ | admin | GET |
| book_create | /manage/books/new/ | admin | GET, POST |
| book_edit | /manage/books/<pk>/edit/ | admin | GET, POST |
| book_delete | /manage/books/<pk>/delete/ | admin | POST |
| (Django admin, inspection only) | /admin/ | superuser | |

## Assumptions (accounts and delivery)

- Any visitor may choose the Administrator role when signing up, as the Phase 2
  and Phase 3 briefs require ("the role picked on the sign-up form").
  Administrators of the site are not Django staff: only the superuser can open
  /admin/.
- Usernames and non-empty emails are unique ignoring case. The form gives a
  friendly error, and database constraints enforce the same rule for writes
  that bypass the form.
- Login ignores the case of the username because sign-up already forbids two
  names that differ only by case.
- The only password rule is the project's StrongPasswordValidator; Django's
  default validators (common passwords, similarity) are not enabled.
- The demo data was entered through the site; passwords are stored hashed. db.sqlite3 is ignored by Git and is added to the delivery zip.
# Browse and Book Lifecycle

## Pages and URLs

| Name | Path | Role | Method |
|---|---|---|---|
| catalogue | /books/ | user | GET (search form) |
| book_detail | /books/<pk>/ | user | GET |
| borrow | /books/<pk>/borrow/ | user | POST |
| return_book | /books/<pk>/return/ | user | POST |
| my_books | /my-books/ | user | GET |
| manage_books | /manage/books/ | admin | GET |
| book_delete | /manage/books/<pk>/delete/ | admin | POST |

## Search form (BookSearchForm, library/search.py)

| Input | Client side | Server side |
|---|---|---|
| title | HTML5 type=search; no other rule | CharField(required=False); icontains |
| author | HTML5 type=search; no other rule | CharField(required=False); icontains |
| category | HTML5 select with "All categories" | ChoiceField(required=False) limited to the Book categories; any other value shows an error and is ignored |
| availability | HTML5 select (All / Available / Borrowed) | ChoiceField(required=False) limited to the two statuses |

The form is submitted with GET, so a result page has a bookmarkable URL, for
example /books/?title=clean&category=Technology. The view starts from all books
and chains one .filter() per filled-in field, so the filters combine. The page
shows the result count, a "no books match" message when nothing is found, a
"Clear all filters" link, and keeps the entered values in the form. Text is
trimmed by the CharField. Results are paginated at 12 books per page, and page
links preserve the active search filters. Invalid page numbers safely resolve
to the last available page.

## Book actions (all POST, CSRF-protected, role-checked, state-checked on the server)

- Borrow: one conditional update,
  `Book.objects.filter(pk=pk, status='Available').update(...)`. If it changed
  zero rows, someone borrowed the book first and the user sees an "already
  borrowed" message. It sets status, borrowed_by and borrow_date together.
- Return: `filter(pk=pk, borrowed_by=request.user)`, so only the borrower can
  return a book. It sets the status back to Available and clears the borrower
  and the date.
- Delete: `filter(pk=pk, status='Available').delete()`. A Borrowed book is
  refused with a message that says why (no dialog is shown for it). For an
  Available book the JavaScript dialog (static/js/admin.js) names the book, says
  that its data will be deleted permanently and that this cannot be undone, and
  offers Cancel and Delete; Delete submits a POST form. A book has no related
  records of its own, so nothing else is deleted with it.
- An unknown book id gives a 404 page. Plain links never change data (GET on an
  action URL returns 405). After each action the user is redirected back with a
  message; the "next" address is followed only if it belongs to this site.

## Assumptions

- The availability filter from Phase 2 is kept in addition to title, author and
  category. An empty search shows every book.
- Books are listed in title order in the catalogue and in id order in the admin
  list.
- All administrators manage one shared catalogue.
- Deleting needs JavaScript (for the confirmation dialog). Without it, an
  Available book cannot be deleted from the site.

## Tests

    python manage.py test library.tests.test_books
