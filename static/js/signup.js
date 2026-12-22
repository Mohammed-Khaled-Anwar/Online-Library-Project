(function () {
  "use strict";

  var form = document.getElementById("signup-form");
  if (!form || !window.LibraryValidation) return;

  // Password match: the field names Django's UserCreationForm uses.
  LibraryValidation.initializePasswordMatch(form, "password1", "password2");

  // Uniqueness checks ask the server (yes/no only) while the user types and
  // report the answer with setCustomValidity. The server checks again on
  // submit, so this is only instant feedback.
  function watchUniqueness(field, url, takenMessage) {
    if (!field || !url) return;
    var timer = null;
    var requestNumber = 0;

    function looksComplete() {
      var value = field.value;
      if (!value) return false;
      if (field.minLength > 0 && value.length < field.minLength) return false;
      if (field.maxLength > 0 && value.length > field.maxLength) return false;
      if (field.pattern && !new RegExp("^(?:" + field.pattern + ")$").test(value)) {
        return false;
      }
      return field.type !== "email" || /^\S+@\S+\.\S+$/.test(value);
    }

    function check() {
      var myRequest = ++requestNumber;
      if (!looksComplete()) {
        field.setCustomValidity("");
        return;
      }
      fetch(url + "?value=" + encodeURIComponent(field.value), {
        headers: { Accept: "application/json" },
        credentials: "same-origin",
      })
        .then(function (response) {
          return response.ok ? response.json() : { taken: false };
        })
        .then(function (data) {
          if (myRequest !== requestNumber) return; // an older answer
          field.setCustomValidity(data.taken ? takenMessage : "");
        })
        .catch(function () {
          if (myRequest === requestNumber) field.setCustomValidity("");
        });
    }

    field.addEventListener("input", function () {
      field.setCustomValidity("");
      window.clearTimeout(timer);
      timer = window.setTimeout(check, 300);
    });
    field.addEventListener("change", check);
    if (field.value) check();
  }

  watchUniqueness(
    form.elements.username,
    form.dataset.checkUsernameUrl,
    "That username is already registered."
  );
  watchUniqueness(
    form.elements.email,
    form.dataset.checkEmailUrl,
    "That email address is already registered."
  );
})();
