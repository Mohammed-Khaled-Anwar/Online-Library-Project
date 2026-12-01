(function () {
  "use strict";

  function showMessage(message, kind) {
    var messageElement = document.getElementById("page-message");
    if (!messageElement) return;
    messageElement.textContent = message;
    messageElement.dataset.kind = kind || "info";
    messageElement.hidden = !message;
  }

  function initializeWhitespaceChecks(form, selector) {
    var fields = form.querySelectorAll(selector);
    fields.forEach(function (field) {
      function checkField() {
        if (field.value && !field.value.trim()) {
          field.setCustomValidity("Please enter text, not only spaces.");
        } else {
          field.setCustomValidity("");
        }
      }
      field.addEventListener("input", checkField);
      field.addEventListener("change", checkField);
      checkField();

      form.addEventListener("submit", checkField);
    });
  }

  function initializePasswordMatch(form) {
    var password = form.querySelector('[name="password"]');
    var confirmation = form.querySelector('[name="confirm_password"]');
    if (!password || !confirmation) return;

    function checkMatch() {
      if (confirmation.value && password.value !== confirmation.value) {
        confirmation.setCustomValidity("Passwords do not match.");
      } else {
        confirmation.setCustomValidity("");
      }
    }

    password.addEventListener("input", checkMatch);
    confirmation.addEventListener("input", checkMatch);
    password.addEventListener("change", checkMatch);
    confirmation.addEventListener("change", checkMatch);
    form.addEventListener("submit", checkMatch);
    checkMatch();
  }

  function trimTextFields(form, selector) {
    form.querySelectorAll(selector).forEach(function (field) {
      field.value = field.value.trim();
      field.setCustomValidity("");
    });
  }

  window.LibraryValidation = {
    showMessage: showMessage,
    initializeWhitespaceChecks: initializeWhitespaceChecks,
    initializePasswordMatch: initializePasswordMatch,
    trimTextFields: trimTextFields,
  };
})();
