# ShopZone — E-Commerce Application

ShopZone is a full-stack e-commerce web application built with a **Flask** REST API backend and a **Vanilla JS + Bootstrap** frontend. It supports product browsing, cart management, checkout with Stripe payments, and order tracking — all backed by **Azure Cosmos DB** and **Redis**.

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [Prerequisites](#prerequisites)
5. [Local Development Setup](#local-development-setup)
   - [Backend](#backend-setup)
   - [Frontend](#frontend-setup)
6. [Environment Variables](#environment-variables)
7. [API Reference](#api-reference)
   - [Authentication](#authentication-endpoints)
   - [Products](#products-endpoints)
   - [Cart](#cart-endpoints)
   - [Orders](#orders-endpoints)
   - [Admin](#admin-endpoints)
8. [Data Models](#data-models)
9. [Frontend Pages](#frontend-pages)
10. [Frontend JavaScript Modules](#frontend-javascript-modules)
11. [Security](#security)
12. [Deployment Notes](#deployment-notes)

---

## Architecture Overview

```
┌─────────────────────────────────────────────┐
│              Browser (Frontend)             │
│  Bootstrap 5 + Vanilla JS (HTML/CSS/JS)     │
└──────────────────────┬──────────────────────┘
                       │ HTTP / REST (JSON)
                       ▼
┌─────────────────────────────────────────────┐
│           Flask REST API (Backend)          │
│  Blueprints: auth · products · cart ·       │
│              orders · admin                 │
│  Middleware: JWT auth · error handlers      │
└────────┬────────────────────────┬───────────┘
         │                        │
         ▼                        ▼
┌────────────────┐      ┌─────────────────────┐
│ Azure Cosmos DB│      │   Redis Cache        │
│  Containers:   │      │  products:category:* │
│  users         │      │  cart:*              │
│  products      │      └─────────────────────┘
│  carts         │
│  orders        │      ┌─────────────────────┐
└────────────────┘      │  Stripe Payments     │
                        │  (PaymentIntents)    │
                        └─────────────────────┘
```

---

## Tech Stack

| Layer      | Technology                                    |
|------------|-----------------------------------------------|
| Frontend   | HTML5, Bootstrap 5.3, Vanilla JavaScript      |
| Backend    | Python 3, Flask 3.1, Flask-CORS               |
| Database   | Azure Cosmos DB (NoSQL, SQL API)              |
| Cache      | Redis 5                                       |
| Auth       | JWT (python-jose), bcrypt                     |
| Payments   | Stripe (PaymentIntents API)                   |
| Storage    | Azure Blob Storage (product images)           |
| Server     | Gunicorn (production), Flask dev server (dev) |

---

## Project Structure

```
cognizant-app/
├── backend/
│   ├── run.py                  # Application entry point
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example            # Environment variable template
│   └── app/
│       ├── __init__.py         # Flask app factory (create_app)
│       ├── blueprints/         # Route handlers
│       │   ├── auth.py         # /api/auth/*
│       │   ├── products.py     # /api/products/*
│       │   ├── cart.py         # /api/cart/*
│       │   ├── orders.py       # /api/orders/*
│       │   └── admin.py        # /api/admin/*
│       ├── core/
│       │   ├── config.py       # App configuration (env vars)
│       │   └── security.py     # JWT creation/decoding, password hashing
│       ├── middleware/
│       │   ├── auth_middleware.py  # token_required / admin_required decorators
│       │   └── error_handler.py   # Global HTTP error handlers
│       ├── models/
│       │   ├── user.py         # User dataclass
│       │   ├── product.py      # Product / ProductVariant dataclasses
│       │   ├── cart.py         # CartItem dataclass
│       │   └── order.py        # Order dataclass
│       └── services/
│           ├── cosmos_service.py   # Cosmos DB CRUD (singleton client)
│           ├── cache_service.py    # Redis get/set/delete helpers
│           └── payment_service.py # Stripe PaymentIntent / Refund (with dummy mode)
└── frontend/
    ├── css/
    │   └── styles.css          # Custom styles (extends Bootstrap)
    ├── js/
    │   ├── api.js              # Centralized fetch wrapper + API objects
    │   ├── auth.js             # Auth state helpers (isLoggedIn, initAuthUI)
    │   ├── cart.js             # Cart rendering and badge management
    │   ├── checkout.js         # Checkout form and Stripe integration
    │   ├── orders.js           # Order history rendering
    │   ├── product-detail.js   # Single product page logic
    │   └── products.js         # Product listing and search
    └── pages/
        ├── index.html          # Home page (hero + categories + featured products)
        ├── products.html       # Product listing by category / search
        ├── product-detail.html # Single product detail + variants
        ├── cart.html           # Shopping cart
        ├── checkout.html       # Checkout form + payment
        ├── order-confirmation.html # Post-checkout confirmation
        ├── orders.html         # Order history
        ├── login.html          # Login form
        └── register.html       # Registration form
```

---

## Prerequisites

- **Python 3.10+**
- **pip** (Python package manager)
- **Redis** — running locally on `localhost:6379` (or via Docker: `docker run -p 6379:6379 redis`)
- **Azure Cosmos DB Emulator** — for local development ([download here](https://learn.microsoft.com/en-us/azure/cosmos-db/local-emulator))
- **Stripe account** — test keys available from the [Stripe Dashboard](https://dashboard.stripe.com/test/apikeys)
- A browser + local HTTP server (e.g. VS Code Live Server, `npx serve`, or Python's `http.server`) for the frontend

---

## Local Development Setup

### Backend Setup

1. **Clone the repository and navigate to the backend:**

   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment:**

   ```bash
   python -m venv venv
   source venv/bin/activate        # Linux / macOS
   venv\Scripts\activate           # Windows
   ```

3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**

   ```bash
   cp .env.example .env
   # Edit .env with your actual values (see Environment Variables below)
   ```

5. **Start the development server:**

   ```bash
   python run.py
   ```

   The API will be available at `http://localhost:5000`.

6. **Production (Gunicorn):**

   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
   ```

### Frontend Setup

The frontend is a static site. Serve it with any HTTP server:

```bash
# Option 1 — Python built-in server (from the frontend/ directory)
cd frontend
python -m http.server 5500

# Option 2 — VS Code Live Server
# Open the project in VS Code and click "Go Live"

# Option 3 — npx serve
npx serve frontend -l 5500
```

Open `http://localhost:5500/pages/index.html` in your browser.

> **Note:** The frontend's `api.js` points to `http://localhost:5000/api` by default. Update the `API_BASE` constant in `frontend/js/api.js` if your backend runs on a different host or port.

---

## Environment Variables

Copy `backend/.env.example` to `backend/.env` and fill in the values:

| Variable                    | Description                                              | Default / Example                            |
|-----------------------------|----------------------------------------------------------|----------------------------------------------|
| `COSMOS_ENDPOINT`           | Azure Cosmos DB endpoint URL                             | `https://localhost:8081/`                    |
| `COSMOS_KEY`                | Cosmos DB primary key                                    | Emulator key                                 |
| `COSMOS_DATABASE`           | Cosmos DB database name                                  | `ecommerce-db`                               |
| `REDIS_URL`                 | Redis connection URL                                     | `redis://localhost:6379`                     |
| `SECRET_KEY`                | Secret used to sign JWT tokens                           | **Must be changed in production**            |
| `JWT_EXPIRY_HOURS`          | JWT token validity in hours                              | `24`                                         |
| `STRIPE_SECRET_KEY`         | Stripe secret key (`sk_test_...` for test mode)          | `sk_test_xxxxxxxxxxxxxxxxxxxx`               |
| `STRIPE_WEBHOOK_SECRET`     | Stripe webhook signing secret                            | `whsec_xxxxxxxxxxxxxxxxxxxx`                 |
| `AZURE_STORAGE_CONNECTION`  | Azure Blob Storage connection string                     | —                                            |
| `BLOB_CONTAINER`            | Azure Blob container name for product images             | `product-images`                             |
| `ALLOWED_ORIGINS`           | Comma-separated list of allowed CORS origins             | `http://localhost:5500,http://127.0.0.1:5500`|
| `FLASK_DEBUG`               | Enable Flask debug mode (`true` / `false`)               | `true`                                       |

> **Stripe Dummy Mode:** The `PaymentService` in `backend/app/services/payment_service.py` has a module-level constant `DUMMY_MODE = True` that disables real Stripe calls by default, which is safe for local development. To enable live Stripe integration, change `DUMMY_MODE = True` to `DUMMY_MODE = False` in that file and ensure `STRIPE_SECRET_KEY` is set correctly in `.env`.

---

## API Reference

All endpoints are prefixed with `/api`. Protected endpoints require a `Bearer` token in the `Authorization` header.

### Authentication Endpoints

| Method | Endpoint            | Auth | Description                                      |
|--------|---------------------|------|--------------------------------------------------|
| POST   | `/api/auth/register` | —   | Register a new user account                      |
| POST   | `/api/auth/login`    | —   | Log in and receive a JWT token                   |
| GET    | `/api/auth/profile`  | ✅  | Get the authenticated user's profile             |

#### POST `/api/auth/register`

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "secret123",
  "name": "Jane Doe"
}
```

**Response `201`:**
```json
{
  "token": "<jwt>",
  "userId": "<uuid>",
  "name": "Jane Doe"
}
```

#### POST `/api/auth/login`

**Request body:**
```json
{
  "email": "user@example.com",
  "password": "secret123"
}
```

**Response `200`:**
```json
{
  "token": "<jwt>",
  "userId": "<uuid>",
  "name": "Jane Doe",
  "role": "customer"
}
```

#### GET `/api/auth/profile`

**Headers:** `Authorization: Bearer <token>`

**Response `200`:** User object (without `passwordHash`).

---

### Products Endpoints

| Method | Endpoint                         | Auth       | Description                            |
|--------|----------------------------------|------------|----------------------------------------|
| GET    | `/api/products/?categoryId=<id>` | —          | List products by category (cached)     |
| GET    | `/api/products/<product_id>`     | —          | Get a single product by ID             |
| GET    | `/api/products/search?q=<term>`  | —          | Full-text search across name/description|
| POST   | `/api/products/`                 | 🔒 Admin   | Create a new product                   |
| PUT    | `/api/products/<product_id>`     | 🔒 Admin   | Update an existing product             |
| DELETE | `/api/products/<product_id>`     | 🔒 Admin   | Delete a product                       |

#### GET `/api/products/?categoryId=electronics`

**Response `200`:**
```json
[
  {
    "id": "<uuid>",
    "categoryId": "electronics",
    "name": "Wireless Headphones",
    "description": "...",
    "price": 79.99,
    "imageUrl": "https://...",
    "variants": [],
    "rating": 4.5,
    "reviewCount": 120
  }
]
```

#### POST `/api/products/` (Admin only)

**Request body:**
```json
{
  "categoryId": "electronics",
  "name": "Wireless Headphones",
  "description": "High quality wireless headphones",
  "price": 79.99,
  "imageUrl": "https://...",
  "variants": [
    { "color": "Black", "stock": 50 },
    { "color": "White", "stock": 30 }
  ]
}
```

---

### Cart Endpoints

All cart endpoints require a valid JWT token (`token_required`).

| Method | Endpoint                              | Auth | Description                   |
|--------|---------------------------------------|------|-------------------------------|
| GET    | `/api/cart/<user_id>`                 | ✅  | Get all items in user's cart  |
| POST   | `/api/cart/<user_id>`                 | ✅  | Add an item to the cart       |
| PUT    | `/api/cart/<user_id>/<product_id>`    | ✅  | Update item quantity          |
| DELETE | `/api/cart/<user_id>/<product_id>`    | ✅  | Remove a specific cart item   |
| DELETE | `/api/cart/<user_id>/clear`           | ✅  | Remove all items from the cart|

#### POST `/api/cart/<user_id>`

**Request body:**
```json
{
  "productId": "<uuid>",
  "name": "Wireless Headphones",
  "price": 79.99,
  "quantity": 2,
  "imageUrl": "https://..."
}
```

**Response `201`:** The upserted cart item document.

#### PUT `/api/cart/<user_id>/<product_id>`

**Request body:**
```json
{ "quantity": 3 }
```

---

### Orders Endpoints

All order endpoints require a valid JWT token.

| Method | Endpoint                                   | Auth | Description                             |
|--------|--------------------------------------------|------|-----------------------------------------|
| POST   | `/api/orders/checkout`                     | ✅  | Create order + Stripe PaymentIntent     |
| POST   | `/api/orders/confirm/<order_id>`           | ✅  | Confirm payment, clear cart             |
| GET    | `/api/orders/<user_id>`                    | ✅  | List all orders for a user              |
| GET    | `/api/orders/<user_id>/<order_id>`         | ✅  | Get a specific order                    |
| POST   | `/api/orders/<user_id>/<order_id>/cancel`  | ✅  | Cancel a `pending_payment` or `confirmed` order |

#### POST `/api/orders/checkout`

**Request body:**
```json
{
  "shippingAddress": {
    "line1": "123 Main St",
    "city": "New York",
    "state": "NY",
    "zip": "10001",
    "country": "US"
  }
}
```

**Response `201`:**
```json
{
  "orderId": "<uuid>",
  "clientSecret": "pi_dummy_..._secret_...",
  "totalAmount": 159.98
}
```

#### POST `/api/orders/confirm/<order_id>`

**Response `200`:**
```json
{ "message": "Order confirmed", "orderId": "<uuid>" }
```

---

### Admin Endpoints

All admin endpoints require a JWT token with `role: "admin"`.

| Method | Endpoint                                     | Auth       | Description                            |
|--------|----------------------------------------------|------------|----------------------------------------|
| GET    | `/api/admin/orders`                          | 🔒 Admin  | List all orders (optional `?status=`)  |
| PUT    | `/api/admin/orders/<order_id>/status`        | 🔒 Admin  | Update order status                    |
| GET    | `/api/admin/users`                           | 🔒 Admin  | List all users (id, email, name, role) |
| GET    | `/api/admin/dashboard`                       | 🔒 Admin  | Get total order and product counts     |

#### PUT `/api/admin/orders/<order_id>/status`

**Request body:**
```json
{
  "status": "shipped",
  "userId": "<user_uuid>"
}
```

#### GET `/api/admin/dashboard`

**Response `200`:**
```json
{
  "totalOrders": 42,
  "totalProducts": 150
}
```

---

## Data Models

### User

| Field          | Type     | Description                          |
|----------------|----------|--------------------------------------|
| `id`           | string   | Cosmos DB document ID (UUID)         |
| `userId`       | string   | Business-level user ID (same as `id`)|
| `email`        | string   | Unique email address                 |
| `passwordHash` | string   | bcrypt-hashed password               |
| `name`         | string   | Display name                         |
| `role`         | string   | `"customer"` (default) or `"admin"`  |
| `addresses`    | array    | Saved shipping addresses             |

### Product

| Field         | Type     | Description                           |
|---------------|----------|---------------------------------------|
| `id`          | string   | UUID                                  |
| `categoryId`  | string   | Partition key (e.g. `"electronics"`)  |
| `name`        | string   | Product name                          |
| `description` | string   | Product description                   |
| `price`       | float    | Price in USD                          |
| `imageUrl`    | string   | URL to product image (optional)       |
| `variants`    | array    | List of `{ size, color, stock }` objects |
| `rating`      | float    | Average rating (0.0–5.0)              |
| `reviewCount` | int      | Number of reviews                     |

### CartItem

| Field       | Type     | Description                              |
|-------------|----------|------------------------------------------|
| `id`        | string   | Composite key: `"{userId}_{productId}"`  |
| `userId`    | string   | Owner of the cart item (partition key)   |
| `productId` | string   | Referenced product ID                    |
| `name`      | string   | Product name (denormalized)              |
| `price`     | float    | Unit price at time of adding             |
| `quantity`  | int      | Item quantity                            |
| `imageUrl`  | string   | Product image URL (optional)             |

### Order

| Field             | Type     | Description                                         |
|-------------------|----------|-----------------------------------------------------|
| `id`              | string   | Cosmos DB document ID (UUID)                        |
| `orderId`         | string   | Business-level order ID (UUID)                      |
| `userId`          | string   | Owner of the order (partition key)                  |
| `items`           | array    | Snapshot of cart items at checkout                  |
| `totalAmount`     | float    | Total order value in USD                            |
| `shippingAddress` | object   | Shipping address fields                             |
| `status`          | string   | `pending_payment`, `confirmed`, `shipped`, `cancelled` |
| `paymentIntentId` | string   | Stripe PaymentIntent ID                             |
| `createdAt`       | string   | ISO 8601 timestamp                                  |

---

## Frontend Pages

| Page                      | File                        | Description                                              |
|---------------------------|-----------------------------|----------------------------------------------------------|
| Home                      | `pages/index.html`          | Hero banner, category grid, featured products            |
| Products                  | `pages/products.html`       | Product listing by `?categoryId=` or `?search=`          |
| Product Detail            | `pages/product-detail.html` | Single product view with variant selection and add-to-cart|
| Cart                      | `pages/cart.html`           | Cart item list, quantity controls, order summary         |
| Checkout                  | `pages/checkout.html`       | Shipping address form + Stripe payment                   |
| Order Confirmation        | `pages/order-confirmation.html` | Post-checkout success page                           |
| Order History             | `pages/orders.html`         | List of past orders with status badges                   |
| Login                     | `pages/login.html`          | Email/password login form                                |
| Register                  | `pages/register.html`       | Account registration form                                |

---

## Frontend JavaScript Modules

### `api.js` — Central API client

- **`apiCall(endpoint, method, body)`** — Wraps `fetch` with JWT injection and 401 redirect.
- **`ProductsAPI`** — `getAll(categoryId)`, `getById(id, categoryId)`, `search(q)`
- **`CartAPI`** — `get(userId)`, `add(userId, item)`, `update(userId, productId, qty)`, `remove(userId, productId)`, `clear(userId)`
- **`OrdersAPI`** — `checkout(payload)`, `confirm(orderId)`, `getAll(userId)`, `getById(userId, orderId)`, `cancel(userId, orderId)`
- **`AuthAPI`** — `login(creds)`, `register(userData)`, `logout()`
- **`showToast(message, type)`** — Bootstrap toast notification helper

### `auth.js` — Auth state helpers

- **`isLoggedIn()`** — Returns `true` if a JWT token is stored in `localStorage`.
- **`getCurrentUserId()`** — Returns the stored `userId` from `localStorage`.
- **`initAuthUI()`** — Shows/hides navbar login, user menu, and logout links based on auth state.

### `cart.js` — Cart UI

- **`updateCartBadge()`** — Fetches cart item count and updates the navbar badge.
- **`renderCartPage()`** — Renders the full cart page with items, quantities, and totals.
- **`changeQty(userId, productId, qty)`** — Updates item quantity (removes item if qty ≤ 0).
- **`removeItem(userId, productId)`** — Removes a single item from the cart.
- **`clearFullCart(userId)`** — Clears all items after confirmation.

---

## Security

- **Passwords** are hashed with **bcrypt** before storage; plain-text passwords are never persisted.
- **JWT tokens** are signed with `HS256` using the application `SECRET_KEY` and expire after `JWT_EXPIRY_HOURS` (default 24 hours).
- **CORS** is restricted to origins listed in `ALLOWED_ORIGINS`.
- The `token_required` decorator validates the JWT on every protected route. The `admin_required` decorator additionally checks that `role == "admin"` in the token payload.
- **Stripe webhook secrets** should be configured to verify webhook event authenticity in production.
- The `SECRET_KEY` **must** be changed to a strong random value before deploying to production.

---

## Deployment Notes

1. **Set all environment variables** in your hosting platform's secrets manager (never commit `.env` to source control).
2. **Replace the default `SECRET_KEY`** with a cryptographically secure random string.
3. **Set `FLASK_DEBUG=false`** and set `DUMMY_MODE = False` in `backend/app/services/payment_service.py` to enable real Stripe payment processing in production.
4. **Cosmos DB containers** must be created before first run with the following partition keys:
   - `users` → `/userId`
   - `products` → `/categoryId`
   - `carts` → `/userId`
   - `orders` → `/userId`
5. **Run with Gunicorn** for production:
   ```bash
   gunicorn -w 4 -b 0.0.0.0:5000 "app:create_app()"
   ```
6. **Frontend** can be deployed as a static site to Azure Static Web Apps, GitHub Pages, Netlify, or any CDN. Update `API_BASE` in `frontend/js/api.js` to point to the production backend URL.
