ONLINE LIBRARY - PHASE 2

RUNNING THE PROJECT

This is a static HTML, CSS, and JavaScript project. For the most reliable
browser behavior, open the project through a local web server:

1. Open a terminal in this project folder.
2. On Windows, run: py -m http.server 8000
   On macOS/Linux, run: python3 -m http.server 8000
3. Open http://localhost:8000/ in a browser.

An already-installed editor live server can also be used. No packages or
external libraries are required. The project was also checked from Chrome's
file view; localhost is recommended because browser cryptography support can
depend on the browser context.

GETTING STARTED

There are no preloaded users or books. Use Sign up to create an account and
choose User or Admin. A User can browse, search, borrow, return, and view their
own borrowed books. An Admin can add, edit, and delete books and view borrowing
status. To create the initial catalogue, sign up as an Admin and add books.

DATA AND SESSIONS

The browser stores data for this project in localStorage. Records remain after
refreshing the page in that browser. User and book IDs are numeric and are
assigned using counters that continue increasing after a record is deleted.

The storage keys are:
  ol_users             User records
  ol_books             Book records
  ol_user_id_counter   Next user ID
  ol_book_id_counter   Next book ID

User records contain an ID, username, email, password hash, and role. Passwords
are not stored as plain text. The project creates a random salt and a SHA-256
hash using the browser's Web Crypto API. This is an educational, browser-only
implementation; it is not a substitute for server-side account security.
localStorage is unsafe for real credentials because anyone with access to the
browser can read or change stored data through DevTools. In Phase 3, real
authentication and credential handling will be implemented on a server.

The current login session is kept in sessionStorage for the browser tab. It
contains the user's ID, username, and role, and is cleared when the user logs
out. The role used for access checks is read again from the stored user record.

Book records contain an ID, title, author, category, description, status,
borrower ID, borrow date, and the creating admin's ID. Editing changes the book
details while preserving its ID and creator. A borrowed book cannot be deleted
or returned by a different user. The due date is displayed as "Not specified"
because the assignment does not define a borrowing duration.

VALIDATION AND CATEGORIES

HTML5 validation rules:
  Sign-up: username is required, 3-20 characters, and must contain only
  letters, numbers, or underscores. Email is required and must be an email
  address. Password is required, at least 8 characters, and must contain an
  uppercase letter, a lowercase letter, and a number. Confirm password is
  required. The current project assigns the role from the sign-up flow.
  Login: username and password are required.
  Book form: title is required and 2-100 characters. Author is required and
  accepts letters, spaces, periods, and hyphens. Category is required.
  Description is required and 20-500 characters.

JavaScript validation and rules:
  Text fields are trimmed and whitespace-only values are rejected. Password
  confirmation must match the password. Usernames and email addresses must be
  unique, ignoring case. A new book starts with Available status. Borrowing
  checks that the book is still available. Returning checks that the logged-in
  user is the borrower. A borrowed book cannot be deleted.

The available categories are Fiction, Self-development, Business, Classic
literature, Science, History, Technology, and Finance.

When the search form is submitted with no filters, the catalogue shows all
books.

LIMITATIONS

This project has no server or database. localStorage is limited to the current
browser and device, and a person with access to browser developer tools can
change stored data. Role checks in a client-only project are for assignment
demonstration and do not provide production-grade security. A real service
should create and verify accounts and permissions on a trusted server.

There is no configured borrowing period, so no due date is calculated.
