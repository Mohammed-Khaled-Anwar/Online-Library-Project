(function () {
  "use strict";

  var user = LibraryAuth.requireRole("user");
  if (!user) return;

  var list = document.getElementById("borrowed-list");
  var template = document.getElementById("borrowed-book-template");
  var emptyState = document.getElementById("empty-state");

  function displayDate(value) {
    if (!value) return "Not recorded";
    var date = new Date(value);
    if (Number.isNaN(date.getTime())) return "Not recorded";
    return date.toLocaleDateString();
  }

  function renderBorrowedBooks() {
    var borrowed = LibraryStorage.getAll("books").filter(function (book) {
      return book.status === "Borrowed" && Number(book.borrowedBy) === Number(user.id);
    });
    list.textContent = "";
    document.getElementById("borrowed-count").textContent =
      borrowed.length + (borrowed.length === 1 ? " Book" : " Books");
    emptyState.hidden = borrowed.length > 0;

    borrowed.forEach(function (book) {
      var card = template.content.cloneNode(true);
      card.querySelectorAll('[data-field="title"]').forEach(function (titleElement) {
        titleElement.textContent = book.title;
      });
      card.querySelector('[data-field="author"]').textContent = book.author;
      card.querySelector('[data-field="category"]').textContent = book.category;
      card.querySelector('[data-field="borrow-date"]').textContent = displayDate(book.borrowDate);
      card.querySelector('[data-field="due-date"]').textContent = "Not specified";
      var button = card.querySelector('[data-action="return"]');
      button.dataset.bookId = String(book.id);
      list.appendChild(card);
    });
  }

  list.addEventListener("click", function (event) {
    var button = event.target.closest('[data-action="return"]');
    if (!button) return;

    var result = LibraryStorage.returnBook(button.dataset.bookId, user.id);
    if (!result.success) {
      LibraryValidation.showMessage(
        "You can only return a book borrowed by your account.",
        "error"
      );
    } else {
      LibraryValidation.showMessage("Book returned successfully.", "success");
    }
    renderBorrowedBooks();
  });

  renderBorrowedBooks();
})();
