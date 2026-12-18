(function () {
  "use strict";

  if (LibraryAuth.redirectIfSignedIn()) return;

  var form = document.getElementById("login-form");
  var content = document.getElementById("auth-content");
  content.hidden = false;
  LibraryValidation.initializeWhitespaceChecks(form, 'input[name="username"]');

  var messageCode = new URLSearchParams(window.location.search).get("message");
  if (messageCode === "login-required") {
    LibraryValidation.showMessage("Please log in to continue.", "info");
  } else if (messageCode === "account-created") {
    LibraryValidation.showMessage(
      "Account created successfully. Please log in.",
      "success"
    );
  } else if (messageCode === "logged-out") {
    LibraryValidation.showMessage("You have been logged out.", "success");
  }

  form.addEventListener("input", function () {
    LibraryValidation.showMessage("");
  });

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    LibraryValidation.trimTextFields(form, 'input[name="username"]');
    if (!form.reportValidity()) return;

    var username = form.elements.username.value.toLowerCase();
    var password = form.elements.password.value;
    var user = LibraryStorage.find("users", function (record) {
      return record.username.toLowerCase() === username;
    });
    var validPassword = user && await LibraryAuth.verifyPassword(password, user.password);

    if (!user || !validPassword) {
      LibraryValidation.showMessage("Invalid username or password.", "error");
      return;
    }

    LibraryAuth.setSession(user);
    window.location.href = user.role === "admin" ? "admin.html" : "Catalogue.html";
  });
})();