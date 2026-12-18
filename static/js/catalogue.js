(function () {
  "use strict";

  var user = LibraryAuth.requireRole("user");
  if (!user) return;

  var form = document.getElementById("filter-form");
  var list = document.getElementById("book-list");
  var template = document.getElementById("book-card-template");
  var emptyState = document.getElementById("empty-state");
  var noResults = document.getElementById("no-results");

  function detailsUrl(id) {
    var query = new URLSearchParams();
    query.set("id", id);
    return "book_details.html?" + query.toString();
  }

  function renderBooks(books, allBookCount) {
    list.textContent = "";
    document.getElementById("total-books").textContent = String(allBookCount);
    document.getElementById("results-count").textContent =
      books.length + (books.length === 1 ? " book" : " books");
    emptyState.hidden = allBookCount > 0;
    noResults.hidden = allBookCount === 0 || books.length > 0;

    books.forEach(function (book) {
      var card = template.content.cloneNode(true);
      card.querySelectorAll('[data-field="title"]').forEach(function (titleElement) {
        titleElement.textContent = book.title;
      });
      card.querySelector('[data-field="author"]').textContent = book.author;
      card.querySelector('[data-field="category"]').textContent = book.category;
      card.querySelector('[data-field="description"]').textContent = book.description;

      var status = card.querySelector('[data-field="status"]');
      var borrowedByCurrentUser = book.status === "Borrowed" &&
        Number(book.borrowedBy) === Number(user.id);
      status.textContent = borrowedByCurrentUser ? "Borrowed by you" : book.status;
      status.classList.add(book.status === "Available" ? "available" : "borrowed");

      card.querySelector('[data-action="details"]').href = detailsUrl(book.id);
      var borrowButton = card.querySelector('[data-action="borrow"]');
      borrowButton.dataset.bookId = String(book.id);
      if (borrowedByCurrentUser) {
        borrowButton.dataset.action = "return";
        borrowButton.textContent = "Return book";
      } else if (book.status !== "Available") {
        borrowButton.disabled = true;
        borrowButton.classList.add("disabled");
        borrowButton.textContent = "Already borrowed";
      }
      list.appendChild(card);
    });
  }

  function applyFilters() {
    var title = form.elements.title.value.trim().toLowerCase();
    var author = form.elements.author.value.trim().toLowerCase();
    var category = form.elements.category.value;
    var availability = form.elements.availability.value;
    var books = LibraryStorage.getAll("books");
    var filtered = books.filter(function (book) {
      var titleMatches = !title || book.title.toLowerCase().includes(title);
      var authorMatches = !author || book.author.toLowerCase().includes(author);
      var categoryMatches = !category ||
        book.category.toLowerCase().replace(/\s+/g, "-") === category;
      var statusMatches = !availability ||
        book.status.toLowerCase() === availability;
      return titleMatches && authorMatches && categoryMatches && statusMatches;
    });
    renderBooks(filtered, books.length);
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    applyFilters();
  });

  document.getElementById("clear-filters").addEventListener("click", function () {
    form.reset();
    LibraryValidation.showMessage("");
    applyFilters();
  });

  list.addEventListener("click", function (event) {
    var button = event.target.closest('[data-action="borrow"], [data-action="return"]');
    if (!button || button.disabled) return;

    var isReturning = button.dataset.action === "return";
    var result = isReturning
      ? LibraryStorage.returnBook(button.dataset.bookId, user.id)
      : LibraryStorage.borrowBook(button.dataset.bookId, user.id);
    if (!result.success) {
      LibraryValidation.showMessage(
        isReturning
          ? "You can only return a book borrowed by your account."
          : result.reason === "unavailable"
            ? "This book has just been borrowed by someone else."
            : "This book is no longer in the catalogue.",
        "error"
      );
    } else {
      LibraryValidation.showMessage(
        isReturning ? "Book returned successfully." : "Book borrowed successfully.",
        "success"
      );
    }
    applyFilters();
  });

  applyFilters();
})();
