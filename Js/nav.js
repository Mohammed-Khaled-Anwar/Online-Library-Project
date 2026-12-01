(function () {
  "use strict";

  var container = document.getElementById("nav-links");
  if (!container) return;

  var user = LibraryAuth.getSession();
  var currentPage = window.location.pathname.split("/").pop() || "index.html";
  var links = [{ text: "Home", href: "index.html" }];

  if (!user) {
    links.push({ text: "Login", href: "Login.html" });
    links.push({ text: "Sign up", href: "signUp.html", className: "nav-signup" });
  } else if (user.role === "admin") {
    links.push({ text: "Admin dashboard", href: "admin.html" });
    links.push({ text: "Add book", href: "book_form.html" });
    links.push({ text: "Log out", href: "#", action: "logout" });
  } else {
    links.push({ text: "Catalogue", href: "Catalogue.html" });
    links.push({ text: "My borrowed books", href: "borrowed_book.html" });
    links.push({ text: "Log out", href: "#", action: "logout" });
  }

  if (user) {
    var username = document.createElement("span");
    username.className = "nav-username";
    username.textContent = "Welcome, " + user.username;
    container.appendChild(username);
  }

  links.forEach(function (linkInfo) {
    var link = document.createElement("a");
    link.href = linkInfo.href;
    link.textContent = linkInfo.text;
    if (linkInfo.className) link.className = linkInfo.className;
    if (linkInfo.href === currentPage) link.classList.add("active");

    if (linkInfo.action === "logout") {
      link.addEventListener("click", function (event) {
        event.preventDefault();
        LibraryAuth.clearSession();
        window.location.href = "index.html?message=logged-out";
      });
    }
    container.appendChild(link);
  });
})();
