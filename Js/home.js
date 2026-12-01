(function () {
  "use strict";

  var signUpLink = document.getElementById("home-signup-link");
  if (LibraryAuth.getSession()) {
    signUpLink.hidden = true;
  }

  var messageCode = new URLSearchParams(window.location.search).get("message");
  if (messageCode === "logged-out") {
    LibraryValidation.showMessage("You have been logged out.", "success");
  }
})();
