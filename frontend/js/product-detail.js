// =========================================================
// product-detail.js — Single product page
// =========================================================

async function loadProductDetail(productId, categoryId) {
  const container = document.getElementById("productDetail");
  if (!productId || !categoryId) {
    container.innerHTML = `<div class="alert alert-danger">Invalid product link.</div>`;
    return;
  }

  try {
    const product = await ProductsAPI.getById(productId, categoryId);
    const stars = renderDetailStars(product.rating || 0);

    container.innerHTML = `
      <nav aria-label="breadcrumb" class="mb-4">
        <ol class="breadcrumb">
          <li class="breadcrumb-item"><a href="index.html">Home</a></li>
          <li class="breadcrumb-item">
            <a href="products.html?categoryId=${product.categoryId}">${product.categoryId}</a>
          </li>
          <li class="breadcrumb-item active">${product.name}</li>
        </ol>
      </nav>
      <div class="row g-5">
        <div class="col-md-5">
          ${product.imageUrl
            ? `<img src="${product.imageUrl}" alt="${product.name}" class="img-fluid rounded shadow" />`
            : `<div class="bg-secondary text-white d-flex align-items-center justify-content-center rounded" style="height:350px;font-size:4rem;">📦</div>`}
        </div>
        <div class="col-md-7">
          <h2 class="fw-bold mb-2">${product.name}</h2>
          <div class="star-rating mb-2">
            ${stars} <span class="text-muted small ms-1">(${product.reviewCount || 0} reviews)</span>
          </div>
          <h3 class="text-primary fw-bold mb-3">$${parseFloat(product.price).toFixed(2)}</h3>
          <p class="text-muted mb-4">${product.description || "No description available."}</p>

          ${(product.variants || []).length ? `
            <div class="mb-3">
              <label class="form-label fw-semibold">Variant</label>
              <select class="form-select w-auto" id="variantSelect">
                ${product.variants.map((v, i) =>
                  `<option value="${i}">${v.color || ""} ${v.size || ""} — Stock: ${v.stock}</option>`
                ).join("")}
              </select>
            </div>` : ""}

          <div class="d-flex align-items-center gap-3 mb-4">
            <label class="fw-semibold">Qty:</label>
            <input type="number" id="qty" class="form-control" value="1" min="1" max="99"
              style="width:80px;" />
          </div>

          <div class="d-grid gap-2 d-md-flex">
            <button class="btn btn-dark btn-lg px-4"
              onclick="addDetailToCart('${product.id}', '${product.name}',
                ${product.price}, '${product.imageUrl || ""}')">
              🛒 Add to Cart
            </button>
            <a href="cart.html" class="btn btn-outline-dark btn-lg px-4">View Cart</a>
          </div>
        </div>
      </div>`;
  } catch (err) {
    container.innerHTML = `<div class="alert alert-danger">Failed to load product: ${err.message}</div>`;
  }
}

function renderDetailStars(rating) {
  return Array.from({ length: 5 }, (_, i) =>
    `<span style="color:${i < Math.round(rating) ? "#ffc107" : "#dee2e6"}; font-size:1.2rem;">★</span>`
  ).join("");
}

function addDetailToCart(productId, name, price, imageUrl) {
  const userId = getCurrentUserId();
  if (!userId) { window.location.href = "login.html"; return; }
  const qty = parseInt(document.getElementById("qty")?.value || 1);
  CartAPI.add(userId, { productId, name, price, quantity: qty, imageUrl: imageUrl || null })
    .then(() => {
      updateCartBadge();
      showToast(`"${name}" added to cart! 🛒`);
    })
    .catch(err => showToast(err.message, "danger"));
}
