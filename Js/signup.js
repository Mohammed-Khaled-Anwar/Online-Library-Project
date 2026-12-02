(function () {
  "use strict";

  if (LibraryAuth.redirectIfSignedIn()) return;

  var form = document.getElementById("signup-form");
  var content = document.getElementById("auth-content");
  content.hidden = false;

  LibraryValidation.initializeWhitespaceChecks(
    form,
    'input[name="username"], input[name="email"]'
  );
  LibraryValidation.initializePasswordMatch(form);

  form.addEventListener("input", function () {
    LibraryValidation.showMessage("");
  });

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    LibraryValidation.trimTextFields(
      form,
      'input[name="username"], input[name="email"]'
    );
    if (!form.reportValidity()) return;
    if (form.elements.password.value !== form.elements.confirm_password.value) {
      form.elements.confirm_password.focus();
      return;
    }

    var username = form.elements.username.value;
    var email = form.elements.email.value;
    var password = form.elements.password.value;
    var users = LibraryStorage.getAll("users");
    var normalizedUsername = username.toLowerCase();
    var normalizedEmail = email.toLowerCase();
    var role = form.elements.role.value;
    var duplicate = users.find(function (user) {
      return user.username.toLowerCase() === normalizedUsername ||
        user.email.toLowerCase() === normalizedEmail;
    });

    if (duplicate) {
      LibraryValidation.showMessage(
        duplicate.username.toLowerCase() === normalizedUsername
          ? "That username is already registered."
          : "That email address is already registered.",
        "error"
      );
      return;
    }

    try {
      var passwordHash = await LibraryAuth.hashPassword(password);
      LibraryStorage.insert("users", {
        username: username,
        email: email,
        password: passwordHash,
        role: role,
      });
      window.location.href = "Login.html?message=account-created";
    } catch (error) {
      LibraryValidation.showMessage(
        "Your account could not be saved. Open this project through localhost and try again.",
        "error"
      );
    }
  });
})();
