// =========================================================
// api.js — Centralized API helper with JWT support
// =========================================================

const API_BASE = "http://localhost:5000/api";

async function apiCall(endpoint, method = "GET", body = null) {
  const headers = { "Content-Type": "application/json" };
  const token = localStorage.getItem("token");
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const options = { method, headers };
  if (body) options.body = JSON.stringify(body);

  const response = await fetch(`${API_BASE}${endpoint}`, options);

  // Redirect to login on 401
  if (response.status === 401) {
    localStorage.removeItem("token");
    localStorage.removeItem("userId");
    window.location.href = "/pages/login.html";
    return;
  }

  let data;
  try { data = await response.json(); } catch { data = {}; }

  if (!response.ok) {
    throw new Error(data.error || data.message || `Error ${response.status}`);
  }

  return data;
}

// ── Products ──────────────────────────────────────────────
const ProductsAPI = {
  getAll:  (categoryId) => apiCall(`/products/?categoryId=${encodeURIComponent(categoryId)}`),
  getById: (id, categoryId) =>
    apiCall(`/products/${id}?categoryId=${encodeURIComponent(categoryId)}`),
  search:  (q) => apiCall(`/products/search?q=${encodeURIComponent(q)}`),
};

// ── Cart ─────────────────────────────────────────────────
const CartAPI = {
  get:    (userId) => apiCall(`/cart/${userId}`),
  add:    (userId, item) => apiCall(`/cart/${userId}`, "POST", item),
  update: (userId, productId, quantity) =>
    apiCall(`/cart/${userId}/${productId}`, "PUT", { quantity }),
  remove: (userId, productId) =>
    apiCall(`/cart/${userId}/${productId}`, "DELETE"),
  clear:  (userId) => apiCall(`/cart/${userId}/clear`, "DELETE"),
};

// ── Orders ────────────────────────────────────────────────
const OrdersAPI = {
  checkout: (payload) => apiCall("/orders/checkout", "POST", payload),
  confirm:  (orderId) => apiCall(`/orders/confirm/${orderId}`, "POST"),
  getAll:   (userId)  => apiCall(`/orders/${userId}`),
  getById:  (userId, orderId) => apiCall(`/orders/${userId}/${orderId}`),
  cancel:   (userId, orderId) =>
    apiCall(`/orders/${userId}/${orderId}/cancel`, "POST"),
};

// ── Auth ─────────────────────────────────────────────────
const AuthAPI = {
  login:    (creds)    => apiCall("/auth/login", "POST", creds),
  register: (userData) => apiCall("/auth/register", "POST", userData),
  logout: () => {
    localStorage.removeItem("token");
    localStorage.removeItem("userId");
    localStorage.removeItem("userName");
    window.location.href = "/pages/login.html";
  },
};

// ── Utility ──────────────────────────────────────────────
function showToast(message, type = "success") {
  let container = document.querySelector(".toast-container");
  if (!container) {
    container = document.createElement("div");
    container.className = "toast-container position-fixed bottom-0 end-0 p-3";
    document.body.appendChild(container);
  }

  const id = `toast-${Date.now()}`;
  container.insertAdjacentHTML(
    "beforeend",
    `<div id="${id}" class="toast text-bg-${type} border-0" role="alert">
       <div class="d-flex">
         <div class="toast-body">${message}</div>
         <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
       </div>
     </div>`
  );
  const el = document.getElementById(id);
  const toast = new bootstrap.Toast(el, { delay: 3000 });
  toast.show();
  el.addEventListener("hidden.bs.toast", () => el.remove());
}
