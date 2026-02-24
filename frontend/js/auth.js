// =========================================================
// auth.js — Auth UI helpers
// =========================================================

function isLoggedIn() {
  return !!localStorage.getItem("token");
}

function getCurrentUserId() {
  return localStorage.getItem("userId");
}

function initAuthUI() {
  const authLinks  = document.getElementById("authLinks");
  const userMenu   = document.getElementById("userMenu");
  const logoutBtn  = document.getElementById("logoutBtn");

  if (isLoggedIn()) {
    if (authLinks)  authLinks.classList.add("d-none");
    if (userMenu)   userMenu.classList.remove("d-none");
    if (logoutBtn)  logoutBtn.classList.remove("d-none");
  } else {
    if (authLinks)  authLinks.classList.remove("d-none");
    if (userMenu)   userMenu.classList.add("d-none");
    if (logoutBtn)  logoutBtn.classList.add("d-none");
  }
}
