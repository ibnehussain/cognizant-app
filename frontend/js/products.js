// =========================================================
// products.js — Product listing and search rendering
// =========================================================

let _allProducts = [];

function renderStars(rating) {
  const full  = Math.floor(rating);
  const half  = rating % 1 >= 0.5 ? 1 : 0;
  const empty = 5 - full - half;
  return (
    "★".repeat(full) +
    (half ? "½" : "") +
    "☆".repeat(empty)
  );
}

function buildProductCard(product) {
  const image = product.imageUrl
    ? `<img src="${product.imageUrl}" alt="${product.name}" />`
    : `<div class="d-flex align-items-center justify-content-center bg-secondary text-white" style="height:200px;">No Image</div>`;
  return `
    <div class="col-sm-6 col-lg-4">
      <div class="card product-card h-100">
        <a href="product-detail.html?id=${product.id}&categoryId=${product.categoryId}">
          ${image}
        </a>
        <div class="card-body d-flex flex-column">
          <h6 class="card-title fw-semibold mb-1">
            <a href="product-detail.html?id=${product.id}&categoryId=${product.categoryId}"
               class="text-decoration-none text-dark">
              ${product.name}
            </a>
          </h6>
          <div class="star-rating mb-1">${renderStars(product.rating || 0)}
            <small class="text-muted ms-1">(${product.reviewCount || 0})</small>
          </div>
          <p class="text-muted small mb-2 flex-grow-1">${(product.description || "").slice(0, 80)}…</p>
          <div class="d-flex justify-content-between align-items-center mt-auto">
            <span class="price">$${parseFloat(product.price).toFixed(2)}</span>
            <button class="btn btn-dark btn-sm"
              onclick="addToCartFromList(${JSON.stringify(product).replace(/"/g,'&quot;')})">
              + Cart
            </button>
          </div>
        </div>
      </div>
    </div>`;
}

async function loadProductsPage(categoryId) {
  const grid = document.getElementById("productGrid");
  try {
    _allProducts = await ProductsAPI.getAll(categoryId);
    renderProductGrid(_allProducts);
    document.getElementById("productCount").textContent =
      `${_allProducts.length} product${_allProducts.length !== 1 ? "s" : ""}`;
  } catch (err) {
    grid.innerHTML = `<div class="col-12 text-center text-danger">Failed to load products: ${err.message}</div>`;
  }
}

async function searchAndRender(query) {
  const grid = document.getElementById("productGrid");
  try {
    _allProducts = await ProductsAPI.search(query);
    renderProductGrid(_allProducts);
    document.getElementById("productCount").textContent =
      `${_allProducts.length} result${_allProducts.length !== 1 ? "s" : ""}`;
  } catch (err) {
    grid.innerHTML = `<div class="col-12 text-center text-danger">Search failed: ${err.message}</div>`;
  }
}

function renderProductGrid(products) {
  const grid = document.getElementById("productGrid");
  if (!products.length) {
    grid.innerHTML = `<div class="col-12 text-center text-muted py-5">No products found.</div>`;
    return;
  }
  grid.innerHTML = products.map(buildProductCard).join("");
}

async function loadFeaturedProducts(categoryId) {
  const container = document.getElementById("featuredProducts");
  try {
    const products = await ProductsAPI.getAll(categoryId);
    const featured = products.slice(0, 4);
    container.innerHTML = featured.map(buildProductCard).join("");
  } catch (err) {
    container.innerHTML = `<div class="col-12 text-muted text-center">Could not load products.</div>`;
  }
}

function sortProducts() {
  const val = document.getElementById("sortSelect").value;
  let sorted = [..._allProducts];
  if (val === "price-asc")  sorted.sort((a, b) => a.price - b.price);
  if (val === "price-desc") sorted.sort((a, b) => b.price - a.price);
  if (val === "rating")     sorted.sort((a, b) => (b.rating || 0) - (a.rating || 0));
  renderProductGrid(sorted);
}

function filterByPrice(max) {
  const filtered = _allProducts.filter(p => p.price <= max);
  renderProductGrid(filtered);
}

function addToCartFromList(product) {
  const userId = getCurrentUserId();
  if (!userId) { window.location.href = "login.html"; return; }
  CartAPI.add(userId, {
    productId: product.id,
    name: product.name,
    price: product.price,
    quantity: 1,
    imageUrl: product.imageUrl || null,
  })
    .then(() => {
      updateCartBadge();
      showToast(`"${product.name}" added to cart! 🛒`);
    })
    .catch(err => showToast(err.message, "danger"));
}
