(function () {
  "use strict";

  var admin = LibraryAuth.requireRole("admin");
  if (!admin) return;

  var tableBody = document.getElementById("book-table-body");
  var template = document.getElementById("book-row-template");
  var emptyState = document.getElementById("empty-state");
  var deleteDialog = document.getElementById("delete-dialog");
  var dialogText = document.getElementById("dialog-text");
  var pendingDeleteId = null;

  var messageCode = new URLSearchParams(window.location.search).get("message");
  if (messageCode === "book-added") {
    LibraryValidation.showMessage("Book added successfully.", "success");
  } else if (messageCode === "book-updated") {
    LibraryValidation.showMessage("Book updated successfully.", "success");
  }

  function editUrl(id) {
    var query = new URLSearchParams();
    query.set("id", id);
    return "book_form.html?" + query.toString();
  }

  function renderDashboard() {
    var books = LibraryStorage.getAll("books");
    var users = LibraryStorage.getAll("users");
    var availableCount = 0;
    var borrowedCount = 0;
    tableBody.textContent = "";

    books.forEach(function (book) {
      if (book.status === "Borrowed") borrowedCount += 1;
      else availableCount += 1;

      var row = template.content.cloneNode(true);
      row.querySelector('[data-field="id"]').textContent = String(book.id);
      row.querySelector('[data-field="title"]').textContent = book.title;
      row.querySelector('[data-field="author"]').textContent = book.author;
      row.querySelector('[data-field="category"]').textContent = book.category;
      var status = row.querySelector('[data-field="status"]');
      status.textContent = book.status;
      status.className = book.status === "Available" ? "admin-available" : "admin-borrowed";

      var borrower = users.find(function (user) {
        return Number(user.id) === Number(book.borrowedBy);
      });
      row.querySelector('[data-field="borrower"]').textContent = borrower ? borrower.username : "Not borrowed Yet";
      var editLink = row.querySelector('[data-action="edit"]');
      editLink.href = editUrl(book.id);
      var deleteButton = row.querySelector('[data-action="delete"]');
      deleteButton.dataset.bookId = String(book.id);
      tableBody.appendChild(row);
    });

    document.getElementById("stat-total").textContent = String(books.length);
    document.getElementById("stat-available").textContent = String(availableCount);
    document.getElementById("stat-borrowed").textContent = String(borrowedCount);
    emptyState.hidden = books.length > 0;
  }

  tableBody.addEventListener("click", function (event) {
    var button = event.target.closest('[data-action="delete"]');
    if (!button) return;

    var book = LibraryStorage.getById("books", button.dataset.bookId);
    if (!book) {
      LibraryValidation.showMessage("That book no longer exists.", "error");
      renderDashboard();
      return;
    }
    if (book.status === "Borrowed") {
      LibraryValidation.showMessage("A borrowed book cannot be deleted.", "error");
      return;
    }

    pendingDeleteId = book.id;
    dialogText.textContent =
      'Delete "' + book.title + '" permanently? This action cannot be undone.';
    deleteDialog.showModal();
  });

  document.getElementById("dialog-cancel").addEventListener("click", function () {
    pendingDeleteId = null;
    deleteDialog.close();
  });

  document.getElementById("dialog-confirm").addEventListener("click", function () {
    var book = LibraryStorage.getById("books", pendingDeleteId);
    if (!book) {
      LibraryValidation.showMessage("That book no longer exists.", "error");
    } else if (book.status === "Borrowed") {
      LibraryValidation.showMessage("A borrowed book cannot be deleted.", "error");
    } else {
      LibraryStorage.remove("books", book.id);
      LibraryValidation.showMessage("Book deleted successfully.", "success");
    }
    pendingDeleteId = null;
    deleteDialog.close();
    renderDashboard();
  });

  deleteDialog.addEventListener("click", function (event) {
    if (event.target === deleteDialog) deleteDialog.close();
  });

  renderDashboard();
})();
