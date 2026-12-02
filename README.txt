ONLINE LIBRARY - PHASE 2
IS231 Web Technology, 2026-2027, First Semester - Project 2

1. RUNNING THE PROJECT

Plain HTML, CSS, and JavaScript. No libraries. Run it through a local server
(password hashing needs the browser's Web Crypto API, which works on localhost):
  Windows: py -m http.server 8000      macOS/Linux: python3 -m http.server 8000
Then open http://localhost:8000/ (an editor Live Server works too).

2. STORAGE

localStorage (one key per table, JSON arrays):
  ol_users, ol_books, plus ol_user_id_counter and ol_book_id_counter
sessionStorage (cleared on logout and when the tab closes):
  ol_session = { id, username, role }   (no password)

Record fields:
  users: id, username, email, password (salt:SHA-256 hash), role (user/admin)
  books: id, title, author, category, description, status (Available/Borrowed),
         borrowedBy (user id or null), borrowDate (or null), createdBy (admin id)

Ids come from the counters, so an id is never reused after a delete. The admin
list finds the borrower's username by looking up borrowedBy.
storage.js: getAll, getById, insert, update, remove, find (returns all matches).
auth.js: setSession, getSession, clearSession, requireLogin, requireRole.
No page script calls localStorage directly.

3. PASSWORDS

Passwords are never saved as plain text: a random salt is added and the result
is hashed with SHA-256 (Web Crypto API); login compares hashes. localStorage is
unsafe for real credentials because anyone can read or change it in DevTools.
Phase 3 will handle authentication properly on a server.

4. SESSIONS AND NAVIGATION

Login goes to Catalogue.html (User) or admin.html (Admin). Logout clears the
session and goes to Login.html with a message. Every protected page runs its
guard first and keeps its content hidden until it passes: a guest goes to
Login, and a user opening a page of the other role is sent to their own home
page. A logged-in user opening Login or Sign-up is sent to their home page.
nav.js builds one navbar from the session role. Stored text is inserted with
textContent only.

5. VALIDATION

HTML5 attributes do the format checks (no novalidate). JavaScript only adds what
attributes cannot do. Every text field is trimmed before saving and
whitespace-only values are rejected.

Sign-up
  HTML5: username required, 3-20 chars, pattern [A-Za-z0-9_]+ with title; email
    type email, required; role required radio (User / Administrator); password
    required, min 8, pattern for upper + lower + digit with title; confirm
    password required.
  JS: confirm equals password (re-checked when either field changes, submit
    blocked on mismatch); username unique and email unique, ignoring case.
Login
  HTML5: username and password required.
  JS: must match a stored user; one generic message, "Invalid username or
    password.", for any wrong combination.
Add / Edit Book (admin)
  HTML5: title required, 2-100; author required, pattern [A-Za-z .-]+ with
    title; category required select (Fiction, Self-development, Business,
    Classic literature, Science, History, Technology, Finance); description
    required, 20-500.
  JS: status is not a form field; new books are saved as Available. Editing
    (?id=) pre-fills the form and keeps id, creator, status, and borrower. An
    unknown id shows "Book not found".
Search (catalogue)
  HTML5: search inputs for title and author, selects for category and status.
  JS: trimmed, case-insensitive, partial match. All filters combine. Shows the
    result count, an empty-state message, a no-results message, and a clear
    button.

6. BORROW, RETURN, DELETE

Borrow re-checks the status at click time, then saves Borrowed, the user's id,
and the date. Return clears them and works only for the user who borrowed the
book; both checks are inside the storage functions. The catalogue, details
page, and My Borrowed Books all read the same record.
Delete on an Available book opens a dialog naming the book, saying it will be
deleted permanently and cannot be undone, with Cancel and Delete. A Borrowed
book cannot be deleted: the admin sees a message and no dialog opens (the status
is checked again on confirm). Admins can edit text fields but never the status
or borrower.

7. ASSUMPTIONS

1. No preloaded data. Demo accounts come from the sign-up form; sign up as an
   Administrator to add the first books.
2. The role is chosen at sign-up. Anyone can pick Administrator (accepted for
   this educational project).
3. All administrators share one catalogue and can edit or delete any book;
   createdBy is still stored.
4. Each book record is one borrowable copy, borrowed by one user at a time.
5. An empty search shows every book. The clear button also shows every book.
6. Category and availability filters are extra filters; all filters combine.
7. Usernames and emails are compared ignoring case.
8. Data lives in one browser's localStorage. The session ends when the tab
   closes or the user logs out.
9. Role and permission checks are for demonstration only and are not
   production security.