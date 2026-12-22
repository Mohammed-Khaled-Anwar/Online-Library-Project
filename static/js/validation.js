(function () {
  "use strict";

  var messageTimer = null;
  var animationTimer = null;
  var hideTimer = null;
  var messageDurationSeconds = 3;

  function showMessage(message, kind) {
    var messageElement = document.getElementById("page-message");
    if (!messageElement) return;

    if (messageTimer) window.clearTimeout(messageTimer);
    if (animationTimer) window.clearTimeout(animationTimer);
    if (hideTimer) window.clearTimeout(hideTimer);
    messageElement.classList.remove("is-hiding");

    if (!message) {
      messageElement.classList.remove("is-visible");
      messageElement.classList.remove("is-hiding");
      messageElement.hidden = true;
      messageElement.textContent = "";
      return;
    }

    messageElement.textContent = message;
    messageElement.dataset.kind = kind || "info";
    messageElement.classList.remove("is-visible");
    messageElement.hidden = false;

    animationTimer = window.setTimeout(function () {
      messageElement.classList.add("is-visible");
    }, 20);

    messageTimer = window.setTimeout(function () {
      messageElement.classList.remove("is-visible");
      messageElement.classList.add("is-hiding");
      hideTimer = window.setTimeout(function () {
        messageElement.hidden = true;
        messageElement.classList.remove("is-hiding");
      }, 320);
    }, messageDurationSeconds * 1000);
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

  function initializePasswordMatch(
    form,
    passwordName,
    confirmationName
  ) {
    var passwordFieldName = passwordName || "password";
    var confirmationFieldName = confirmationName || "confirm_password";
    var password = form.querySelector('[name="' + passwordFieldName + '"]');
    var confirmation = form.querySelector(
      '[name="' + confirmationFieldName + '"]'
    );
    var errorMessage = document.getElementById("password-match-error");
    if (!password || !confirmation) return;

    function checkMatch() {
      var passwordsDiffer = Boolean(
        confirmation.value && password.value !== confirmation.value
      );
      // Report the mismatch the same way the browser reports its own checks,
      // so the browser blocks the submit and shows the message.
      confirmation.setCustomValidity(
        passwordsDiffer ? "Passwords do not match." : ""
      );
      if (errorMessage) errorMessage.hidden = !passwordsDiffer;
      confirmation.setAttribute("aria-invalid", String(passwordsDiffer));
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
