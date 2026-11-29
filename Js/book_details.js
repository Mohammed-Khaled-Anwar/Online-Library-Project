(function () {
  "use strict";

  var user = LibraryAuth.requireRole("user");
  if (!user) return;

  var id = new URLSearchParams(window.location.search).get("id");
  var notFound = document.getElementById("not-found");
  var detail = document.getElementById("book-detail");
  var actionButton = document.getElementById("action-button");
  var currentBook = null;

  function showNotFound() {
    currentBook = null;
    notFound.hidden = false;
    detail.hidden = true;
  }

  function renderBook() {
    currentBook = id === null ? null : LibraryStorage.getById("books", id);
    if (!currentBook) {
      showNotFound();
      return;
    }

    notFound.hidden = true;
    detail.hidden = false;
    document.getElementById("book-id").textContent = "Book ID " + currentBook.id;
    document.getElementById("book-title").textContent = currentBook.title;
    document.querySelector('[data-field="cover-title"]').textContent = currentBook.title;
    document.querySelector('[data-field="cover-author"]').textContent = currentBook.author;
    document.querySelector('[data-field="author"]').textContent = currentBook.author;
    document.querySelector('[data-field="category"]').textContent = currentBook.category;
    document.querySelector('[data-field="description"]').textContent = currentBook.description;

    var status = document.getElementById("book-status");
    status.textContent = currentBook.status;
    status.className = "status " + currentBook.status.toLowerCase();
    var availability = document.getElementById("availability-text");
    availability.textContent = currentBook.status;
    availability.className = currentBook.status === "Available" ? "available-text" : "";

    var actionHeading = document.getElementById("action-heading");
    var actionHint = document.getElementById("action-hint");
    actionButton.disabled = false;
    actionButton.className = "borrow-button";

    if (currentBook.status === "Available") {
      actionHeading.textContent = "This book is available";
      actionHint.textContent = "Borrow it to add it to your borrowed books.";
      actionButton.textContent = "Borrow book";
      actionButton.dataset.action = "borrow";
    } else if (Number(currentBook.borrowedBy) === Number(user.id)) {
      actionHeading.textContent = "You have borrowed this book";
      actionHint.textContent = "Return it when you are finished reading.";
      actionButton.textContent = "Return book";
      actionButton.dataset.action = "return";
    } else {
      actionHeading.textContent = "This book is currently borrowed";
      actionHint.textContent = "It will become available after it is returned.";
      actionButton.textContent = "Currently borrowed";
      actionButton.disabled = true;
      actionButton.classList.add("disabled-button");
      actionButton.removeAttribute("data-action");
    }
  }

  actionButton.addEventListener("click", function () {
    if (!currentBook) return;

    var result;
    if (actionButton.dataset.action === "borrow") {
      result = LibraryStorage.borrowBook(currentBook.id, user.id);
      if (!result.success) {
        LibraryValidation.showMessage(
          result.reason === "unavailable"
            ? "This book has just been borrowed by someone else."
            : "This book is no longer in the catalogue.",
          "error"
        );
      } else {
        LibraryValidation.showMessage("Book borrowed successfully.", "success");
      }
    } else if (actionButton.dataset.action === "return") {
      result = LibraryStorage.returnBook(currentBook.id, user.id);
      if (!result.success) {
        LibraryValidation.showMessage("You can only return a book borrowed by your account.", "error");
      } else {
        LibraryValidation.showMessage("Book returned successfully.", "success");
      }
    }
    renderBook();
  });

  renderBook();
})();
