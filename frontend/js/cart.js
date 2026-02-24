// =========================================================
// cart.js — Cart rendering and badge management
// =========================================================

async function updateCartBadge() {
  const badge = document.getElementById("cartBadge");
  if (!badge) return;
  const userId = getCurrentUserId();
  if (!userId) { badge.textContent = "0"; return; }
  try {
    const items = await CartAPI.get(userId);
    const total = items.reduce((sum, i) => sum + (i.quantity || 1), 0);
    badge.textContent = total;
  } catch { badge.textContent = "0"; }
}

async function renderCartPage() {
  const container = document.getElementById("cartContent");
  if (!container) return;

  const userId = getCurrentUserId();
  if (!userId) {
    container.innerHTML = `
      <div class="text-center py-5">
        <p class="text-muted">Please log in to view your cart.</p>
        <a href="login.html?redirect=cart.html" class="btn btn-dark">Login</a>
      </div>`;
    return;
  }

  try {
    const items = await CartAPI.get(userId);
    if (!items.length) {
      container.innerHTML = `
        <div class="text-center py-5">
          <div class="display-1">🛒</div>
          <p class="text-muted mt-3">Your cart is empty.</p>
          <a href="index.html" class="btn btn-dark">Start Shopping</a>
        </div>`;
      return;
    }

    const total = items.reduce((sum, i) => sum + i.price * (i.quantity || 1), 0);
    container.innerHTML = `
      <div class="row">
        <div class="col-md-8">
          ${items.map(item => `
            <div class="cart-item" id="cart-item-${item.productId}">
              ${item.imageUrl
                ? `<img src="${item.imageUrl}" alt="${item.name}" />`
                : `<div class="d-flex align-items-center justify-content-center bg-secondary text-white rounded" style="width:80px;height:80px;">📦</div>`}
              <div class="flex-grow-1">
                <h6 class="mb-0 fw-semibold">${item.name}</h6>
                <small class="text-muted">$${parseFloat(item.price).toFixed(2)} each</small>
              </div>
              <div class="d-flex align-items-center gap-2">
                <button class="btn btn-outline-secondary btn-sm"
                  onclick="changeQty('${userId}','${item.productId}',${(item.quantity||1)-1})">−</button>
                <span class="fw-bold">${item.quantity || 1}</span>
                <button class="btn btn-outline-secondary btn-sm"
                  onclick="changeQty('${userId}','${item.productId}',${(item.quantity||1)+1})">+</button>
              </div>
              <div class="fw-bold text-primary ms-2">
                $${(item.price * (item.quantity || 1)).toFixed(2)}
              </div>
              <button class="btn btn-outline-danger btn-sm ms-2"
                onclick="removeItem('${userId}','${item.productId}')">✕</button>
            </div>`).join("")}
        </div>
        <div class="col-md-4">
          <div class="card p-4">
            <h5 class="fw-bold mb-3">Order Summary</h5>
            <div class="d-flex justify-content-between mb-2">
              <span>Subtotal (${items.length} item${items.length>1?"s":""})</span>
              <span>$${total.toFixed(2)}</span>
            </div>
            <div class="d-flex justify-content-between mb-3 text-muted small">
              <span>Shipping</span><span>FREE</span>
            </div>
            <hr />
            <div class="d-flex justify-content-between fw-bold fs-5 mb-4">
              <span>Total</span><span>$${total.toFixed(2)}</span>
            </div>
            <a href="checkout.html" class="btn btn-success w-100 mb-2">Proceed to Checkout</a>
            <button class="btn btn-outline-danger w-100" onclick="clearFullCart('${userId}')">
              Clear Cart
            </button>
          </div>
        </div>
      </div>`;
    updateCartBadge();
  } catch (err) {
    container.innerHTML = `<div class="alert alert-danger">Failed to load cart: ${err.message}</div>`;
  }
}

async function changeQty(userId, productId, qty) {
  if (qty <= 0) { await removeItem(userId, productId); return; }
  try {
    await CartAPI.update(userId, productId, qty);
    await renderCartPage();
  } catch (err) { showToast(err.message, "danger"); }
}

async function removeItem(userId, productId) {
  try {
    await CartAPI.remove(userId, productId);
    await renderCartPage();
    showToast("Item removed from cart.", "warning");
  } catch (err) { showToast(err.message, "danger"); }
}

async function clearFullCart(userId) {
  if (!confirm("Clear all cart items?")) return;
  try {
    await CartAPI.clear(userId);
    await renderCartPage();
    showToast("Cart cleared.", "warning");
  } catch (err) { showToast(err.message, "danger"); }
}
