from flask import Blueprint, request, jsonify
from app.services.cosmos_service import CosmosService
from app.services.cache_service import CacheService
from app.middleware.auth_middleware import admin_required
from app.models.product import Product
from app.core.config import Config

products_bp = Blueprint("products", __name__, url_prefix="/api/products")


@products_bp.route("/", methods=["GET"])
def get_products():
    category_id = request.args.get("categoryId")
    if not category_id:
        return jsonify({"error": "categoryId is required"}), 400

    # ✅ Check Redis cache first
    cached = CacheService.get(CacheService.products_key(category_id))
    if cached:
        return jsonify(cached), 200

    products = CosmosService.query_items(
        Config.PRODUCTS_CONTAINER,
        "SELECT * FROM c WHERE c.categoryId = @categoryId",
        [{"name": "@categoryId", "value": category_id}],
        partition_key=category_id,
    )
    CacheService.set(CacheService.products_key(category_id), products, CacheService.PRODUCT_TTL)
    return jsonify(products), 200


@products_bp.route("/<product_id>", methods=["GET"])
def get_product(product_id):
    category_id = request.args.get("categoryId")
    item = CosmosService.get_item(Config.PRODUCTS_CONTAINER, product_id, category_id)
    if not item:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(item), 200


@products_bp.route("/search", methods=["GET"])
def search_products():
    q = request.args.get("q", "").lower()
    if not q:
        return jsonify([]), 200
    # Cross-partition search — use Azure Cognitive Search in production
    results = CosmosService.query_items(
        Config.PRODUCTS_CONTAINER,
        "SELECT * FROM c WHERE CONTAINS(LOWER(c.name), @q) OR CONTAINS(LOWER(c.description), @q)",
        [{"name": "@q", "value": q}],
    )
    return jsonify(results), 200


@products_bp.route("/", methods=["POST"])
@admin_required
def create_product():
    data = request.get_json()
    product = Product.from_dict(data)
    result = CosmosService.upsert_item(Config.PRODUCTS_CONTAINER, product.to_dict())
    CacheService.delete(CacheService.products_key(product.categoryId))
    return jsonify(result), 201


@products_bp.route("/<product_id>", methods=["PUT"])
@admin_required
def update_product(product_id):
    data = request.get_json()
    data["id"] = product_id
    result = CosmosService.upsert_item(Config.PRODUCTS_CONTAINER, data)
    CacheService.delete(CacheService.products_key(data.get("categoryId", "")))
    return jsonify(result), 200


@products_bp.route("/<product_id>", methods=["DELETE"])
@admin_required
def delete_product(product_id):
    category_id = request.args.get("categoryId")
    CosmosService.delete_item(Config.PRODUCTS_CONTAINER, product_id, category_id)
    CacheService.delete(CacheService.products_key(category_id))
    return jsonify({"message": "Product deleted"}), 200
