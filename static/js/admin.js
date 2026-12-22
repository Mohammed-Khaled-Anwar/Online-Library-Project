(function () {
  "use strict";

  var dialog = document.getElementById("delete-dialog");
  var form = document.getElementById("delete-form");
  var text = document.getElementById("dialog-text");

  document.querySelectorAll(".delete-btn[data-url]").forEach(function (button) {
    button.addEventListener("click", function () {
      form.action = button.dataset.url;
      text.textContent =
        'Delete "' + button.dataset.title +
        '"? Its data will be deleted permanently. This action cannot be undone.';
      dialog.showModal();
    });
  });

  document.getElementById("dialog-cancel").addEventListener("click", function () {
    dialog.close();
  });
})();
