// =========================================================
// checkout.js — Stripe payment + order checkout
// =========================================================

let stripe, cardElement;

async function initCheckout() {
  const userId = getCurrentUserId();
  if (!userId) return;

  // Load cart for summary
  try {
    const items = await CartAPI.get(userId);
    if (!items.length) {
      window.location.href = "cart.html";
      return;
    }

    const total = items.reduce((s, i) => s + i.price * (i.quantity || 1), 0);
    document.getElementById("orderTotal").textContent = `$${total.toFixed(2)}`;
    document.getElementById("orderSummary").innerHTML = items
      .map(i => `
        <div class="d-flex justify-content-between mb-2">
          <span class="text-muted">${i.name} × ${i.quantity || 1}</span>
          <span>$${(i.price * (i.quantity || 1)).toFixed(2)}</span>
        </div>`)
      .join("");
  } catch (err) {
    showToast("Could not load cart: " + err.message, "danger");
    return;
  }

  // Initialize Stripe Elements
  const stripeKey = "pk_test_YOUR_PUBLISHABLE_KEY"; // Replace with your Stripe public key
  stripe      = Stripe(stripeKey);
  const elements = stripe.elements();
  cardElement    = elements.create("card", {
    style: { base: { fontSize: "16px", color: "#212529" } },
  });
  cardElement.mount("#card-element");
  cardElement.on("change", ({ error }) => {
    const errDiv = document.getElementById("card-errors");
    errDiv.textContent = error ? error.message : "";
  });

  // Form submit
  document.getElementById("checkoutForm").addEventListener("submit", handleCheckout);
}

async function handleCheckout(e) {
  e.preventDefault();
  const btn = document.getElementById("payBtn");
  const errDiv = document.getElementById("checkoutError");
  btn.disabled = true;
  btn.textContent = "Processing...";
  errDiv.classList.add("d-none");

  const userId = getCurrentUserId();
  const shippingAddress = {
    firstName: document.getElementById("firstName").value,
    lastName:  document.getElementById("lastName").value,
    address:   document.getElementById("address").value,
    city:      document.getElementById("city").value,
    state:     document.getElementById("state").value,
    zip:       document.getElementById("zip").value,
  };

  try {
    // 1. Create order + PaymentIntent on backend
    const { orderId, clientSecret } = await OrdersAPI.checkout({ shippingAddress });

    // 2. Confirm card payment with Stripe
    const { error, paymentIntent } = await stripe.confirmCardPayment(clientSecret, {
      payment_method: { card: cardElement },
    });

    if (error) {
      errDiv.textContent = error.message;
      errDiv.classList.remove("d-none");
      btn.disabled = false;
      btn.textContent = "💳 Pay Now";
      return;
    }

    // 3. Confirm order on backend
    await OrdersAPI.confirm(orderId);
    window.location.href = `order-confirmation.html?orderId=${orderId}`;
  } catch (err) {
    errDiv.textContent = err.message || "Payment failed. Please try again.";
    errDiv.classList.remove("d-none");
    btn.disabled = false;
    btn.textContent = "💳 Pay Now";
  }
}
