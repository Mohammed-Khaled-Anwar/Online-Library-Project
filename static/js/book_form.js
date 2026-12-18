(function () {
  "use strict";

  var form = document.querySelector(".book-form-box form");
  if (!form || !window.LibraryValidation) return;

  var textSelector =
    'input[name="title"], input[name="author"], textarea[name="description"]';

  LibraryValidation.initializeWhitespaceChecks(form, textSelector);

  form.addEventListener("submit", function (event) {
    LibraryValidation.trimTextFields(form, textSelector);
    if (!form.reportValidity()) event.preventDefault();
  });
})();
