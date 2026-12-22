(function () {
  "use strict";

  var form = document.getElementById("login-form");
  if (!form || !window.LibraryValidation) return;

  // required is an HTML5 attribute; JavaScript only rejects a username made
  // of spaces, which required accepts.
  LibraryValidation.initializeWhitespaceChecks(form, 'input[name="username"]');

  form.addEventListener("submit", function () {
    LibraryValidation.trimTextFields(form, 'input[name="username"]');
  });

  // Hide the server's "invalid login" banner once the user edits a field.
  var banner = document.querySelector(".login-box .form-errors");
  if (banner) {
    form.addEventListener("input", function () {
      banner.hidden = true;
    });
  }
})();
