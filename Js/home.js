(function () {
  "use strict";

  var messageCode = new URLSearchParams(window.location.search).get("message");
  if (messageCode === "logged-out") {
    LibraryValidation.showMessage("You have been logged out.", "success");
  }
})();
