(function () {
  "use strict";

  var admin = LibraryAuth.requireRole("admin");
  if (!admin) return;

  var form = document.getElementById("book-form");
  var formBox = document.querySelector(".book-form-box");
  var notFound = document.getElementById("not-found");
  var formTitle = document.getElementById("form-title");
  var bookId = new URLSearchParams(window.location.search).get("id");
  var existingBook = null;

  function showNotFound() {
    formBox.hidden = true;
    notFound.hidden = false;
  }

  if (bookId !== null) {
    existingBook = LibraryStorage.getById("books", bookId);
    if (!existingBook) {
      showNotFound();
      return;
    }

    formTitle.textContent = "Edit Book";
    form.elements.title.value = existingBook.title;
    form.elements.author.value = existingBook.author;
    form.elements.category.value = existingBook.category;
    form.elements.description.value = existingBook.description;
  }

  LibraryValidation.initializeWhitespaceChecks(
    form,
    'input[name="title"], input[name="author"], textarea[name="description"]'
  );
  form.addEventListener("input", function () {
    LibraryValidation.showMessage("");
  });

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    LibraryValidation.trimTextFields(
      form,
      'input[name="title"], input[name="author"], textarea[name="description"]'
    );
    if (!form.reportValidity()) return;

    var changes = {
      title: form.elements.title.value,
      author: form.elements.author.value,
      category: form.elements.category.value,
      description: form.elements.description.value,
    };

    if (existingBook) {
      var updated = LibraryStorage.update("books", existingBook.id, changes);
      if (!updated) {
        showNotFound();
        return;
      }
      window.location.href = "admin.html?message=book-updated";
      return;
    }

    changes.status = "Available";
    changes.borrowedBy = null;
    changes.borrowDate = null;
    changes.createdBy = admin.id;
    LibraryStorage.insert("books", changes);
    window.location.href = "admin.html?message=book-added";
  });
})();
