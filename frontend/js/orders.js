// =========================================================
// orders.js — Order history rendering
// =========================================================

const STATUS_BADGE = {
  pending_payment: "warning text-dark",
  confirmed:       "primary",
  shipped:         "info text-dark",
  delivered:       "success",
  cancelled:       "danger",
};

async function loadOrders() {
  const container = document.getElementById("ordersContainer");
  const userId = getCurrentUserId();
  if (!userId) return;

  try {
    const orders = await OrdersAPI.getAll(userId);
    if (!orders.length) {
      container.innerHTML = `
        <div class="text-center py-5">
          <div class="display-1">📦</div>
          <p class="text-muted mt-3">You have no orders yet.</p>
          <a href="index.html" class="btn btn-dark">Start Shopping</a>
        </div>`;
      return;
    }

    container.innerHTML = orders.map(order => `
      <div class="order-card">
        <div class="order-header">
          <div>
            <span class="fw-bold">Order #${order.orderId?.slice(-8).toUpperCase() || order.id?.slice(-8).toUpperCase()}</span>
            <span class="text-muted ms-3 small">${new Date(order.createdAt).toLocaleDateString()}</span>
          </div>
          <span class="badge bg-${STATUS_BADGE[order.status] || "secondary"}">
            ${order.status?.replace("_", " ").toUpperCase()}
          </span>
        </div>
        <div class="p-3">
          ${(order.items || []).map(item => `
            <div class="d-flex align-items-center gap-3 mb-2">
              ${item.imageUrl
                ? `<img src="${item.imageUrl}" alt="${item.name}" style="width:50px;height:50px;object-fit:cover;border-radius:6px;">`
                : `<div class="bg-secondary text-white d-flex align-items-center justify-content-center rounded" style="width:50px;height:50px;">📦</div>`}
              <div class="flex-grow-1">
                <div class="fw-semibold">${item.name}</div>
                <small class="text-muted">Qty: ${item.quantity} × $${parseFloat(item.price).toFixed(2)}</small>
              </div>
              <div class="fw-bold">$${(item.price * item.quantity).toFixed(2)}</div>
            </div>`).join("")}
          <hr />
          <div class="d-flex justify-content-between fw-bold">
            <span>Order Total</span>
            <span>$${parseFloat(order.totalAmount).toFixed(2)}</span>
          </div>
          ${order.status === "confirmed" ? `
            <button class="btn btn-outline-danger btn-sm mt-3"
              onclick="cancelOrder('${userId}','${order.id}')">
              Cancel Order
            </button>` : ""}
        </div>
      </div>`).join("");
  } catch (err) {
    container.innerHTML = `<div class="alert alert-danger">Failed to load orders: ${err.message}</div>`;
  }
}

async function cancelOrder(userId, orderId) {
  if (!confirm("Are you sure you want to cancel this order?")) return;
  try {
    await OrdersAPI.cancel(userId, orderId);
    showToast("Order cancelled.", "warning");
    loadOrders();
  } catch (err) {
    showToast(err.message, "danger");
  }
}
