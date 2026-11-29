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

The current login session is kept in sessionStorage for the browser tab. It
contains the user's ID, username, and role, and is cleared when the user logs
out. The role used for access checks is read again from the stored user record.

Book records contain an ID, title, author, category, description, status,
borrower ID, borrow date, and the creating admin's ID. Editing changes the book
details while preserving its ID and creator. A borrowed book cannot be deleted
or returned by a different user. The due date is displayed as "Not specified"
because the assignment does not define a borrowing duration.

VALIDATION AND CATEGORIES

Forms keep native browser validation enabled and add simple JavaScript checks
for whitespace-only text and matching password confirmation. Usernames must
contain 3-20 letters, numbers, or underscores. Passwords must have at least 8
characters, including uppercase, lowercase, and a number.

The available categories are Fiction, Self-development, Business, Classic
literature, Science, History, Technology, and Finance.

LIMITATIONS

This project has no server or database. localStorage is limited to the current
browser and device, and a person with access to browser developer tools can
change stored data. Role checks in a client-only project are for assignment
demonstration and do not provide production-grade security. A real service
should create and verify accounts and permissions on a trusted server.

There is no configured borrowing period, so no due date is calculated.
