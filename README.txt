# Member A - Foundation and Book Entry

## Responsibilities completed

Member A implemented the Django foundation, database models, shared project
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

### User

`accounts.User` extends Django's `AbstractUser` and adds the roles `user` and
`admin`. New users default to the `user` role.

### Book

`library.Book` stores the title, author, category, description, availability
status, borrower, borrow date, and creating user. Title, author, and
description rules are enforced by model validators. Borrower deletion
uses `PROTECT` so a user with borrowed books cannot be deleted accidentally, while
the creating user uses `SET_NULL` so books remain available if their creator
is removed. These choices preserve borrowing history and prevent orphaned
borrower references.

Status, borrower, borrow date, and creator are system-managed fields and are
never included in `BookForm`.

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

The form uses Django CSRF protection, server-side errors, HTML validation
attributes, and the shared client-side validation JavaScript. The browser
validation is only user feedback; the server validation remains authoritative.

## Testing

Run the Member A tests with:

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
- Member B implements the password-validator class referenced by settings.
- Member B and Member C provide the named account, catalogue, and management
  URLs used by the shared templates and redirects.
- A Django superuser is intended for `/admin/` inspection. The project role
  used by the application pages is still controlled separately by the
  `role` field; a demo administrator should have `role="admin"`.
# Member B - Accounts and Delivery

## How to run the project from a clean copy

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
end when the browser closes (SESSION_EXPIRE_AT_BROWSER_CLOSE = True).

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
- Usernames and emails are unique ignoring case. Uniqueness is enforced in the
  form (a friendly error) rather than by a database constraint.
- Login ignores the case of the username because sign-up already forbids two
  names that differ only by case.
- The only password rule is the project's StrongPasswordValidator; Django's
  default validators (common passwords, similarity) are not enabled.
- The demo data was created through the same models the site uses; passwords
  are hashed. db.sqlite3 is ignored by Git and is added to the delivery zip.


# Member C - Catalogue and Book Lifecycle

[PENDING: Member C adds README_parts/C.txt, then re-run:
 cat README_parts/A.txt README_parts/B.txt README_parts/C.txt > README.txt]
