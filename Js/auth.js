(function () {
  "use strict";

  var sessionKey = "ol_session";
  var tabKey = "ol_session_tab_id";

  var tabId = window.name;
  if (!tabId || tabId.indexOf("ol_tab_") !== 0) {
    tabId = "ol_tab_" + Date.now() + "_" + Math.random().toString(16).slice(2);
    window.name = tabId;
  }
  var storedTabId = sessionStorage.getItem(tabKey);
  if (storedTabId && storedTabId !== tabId) sessionStorage.removeItem(sessionKey);
  sessionStorage.setItem(tabKey, tabId);

  function getSession() {
    var saved;
    try {
      saved = JSON.parse(sessionStorage.getItem(sessionKey) || "null");
    } catch (error) {
      return null;
    }

    if (!saved || !saved.id || !window.LibraryStorage) return null;
    var user = LibraryStorage.getById("users", saved.id);
    if (!user || user.username !== saved.username) return null;
    return { id: user.id, username: user.username, role: user.role };
  }

  function setSession(user) {
    sessionStorage.setItem(sessionKey, JSON.stringify({
      id: user.id,
      username: user.username,
      role: user.role,
    }));
  }

  function clearSession() {
    sessionStorage.removeItem(sessionKey);
  }

  function hideMainContent() {
    var mainElements = document.querySelectorAll("main");
    mainElements.forEach(function (mainElement) {
      mainElement.hidden = true;
    });
  }

  function requireLogin() {
    var user = getSession();
    if (!user) {
      hideMainContent();
      window.location.replace("Login.html?message=login-required");
      return null;
    }
    return user;
  }

  function requireRole(role) {
    hideMainContent();
    var user = requireLogin();
    if (!user) return null;

    if (user.role !== role) {
      window.location.replace(user.role === "admin" ? "admin.html" : "Catalogue.html");
      return null;
    }

    var mainElements = document.querySelectorAll("main");
    mainElements.forEach(function (mainElement) {
      mainElement.hidden = false;
    });
    return user;
  }

  function redirectIfSignedIn() {
    var user = getSession();
    if (!user) return false;
    window.location.replace(user.role === "admin" ? "admin.html" : "Catalogue.html");
    return true;
  }

  function toHex(bytes) {
    var result = "";
    for (var i = 0; i < bytes.length; i += 1) {
      result += bytes[i].toString(16).padStart(2, "0");
    }
    return result;
  }

  async function hashPassword(password) {
    if (!window.crypto || !crypto.subtle || !window.TextEncoder) {
      throw new Error("Password hashing is unavailable in this browser context.");
    }
    var salt = crypto.getRandomValues(new Uint8Array(16));
    var saltText = toHex(salt);
    var input = new TextEncoder().encode(saltText + password);
    var digest = await crypto.subtle.digest("SHA-256", input);
    return saltText + ":" + toHex(new Uint8Array(digest));
  }

  async function verifyPassword(password, storedPassword) {
    if (!storedPassword || storedPassword.indexOf(":") === -1) return false;
    if (!window.crypto || !crypto.subtle || !window.TextEncoder) return false;
    var parts = storedPassword.split(":");
    var input = new TextEncoder().encode(parts[0] + password);
    var digest = await crypto.subtle.digest("SHA-256", input);
    return toHex(new Uint8Array(digest)) === parts[1];
  }

  window.LibraryAuth = {
    setSession: setSession,
    getSession: getSession,
    clearSession: clearSession,
    requireLogin: requireLogin,
    requireRole: requireRole,
    redirectIfSignedIn: redirectIfSignedIn,
    hashPassword: hashPassword,
    verifyPassword: verifyPassword,
  };
})();
