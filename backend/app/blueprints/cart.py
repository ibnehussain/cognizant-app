from flask import Blueprint, request, jsonify
from app.services.cosmos_service import CosmosService
from app.services.cache_service import CacheService
from app.middleware.auth_middleware import token_required
from app.models.cart import CartItem
from app.core.config import Config
from flask import g

cart_bp = Blueprint("cart", __name__, url_prefix="/api/cart")


@cart_bp.route("/<user_id>", methods=["GET"])
@token_required
def get_cart(user_id):
    cached = CacheService.get(CacheService.cart_key(user_id))
    if cached:
        return jsonify(cached), 200

    items = CosmosService.query_items(
        Config.CARTS_CONTAINER,
        "SELECT * FROM c WHERE c.userId = @userId",
        [{"name": "@userId", "value": user_id}],
        partition_key=user_id,
    )
    CacheService.set(CacheService.cart_key(user_id), items, CacheService.CART_TTL)
    return jsonify(items), 200


@cart_bp.route("/<user_id>", methods=["POST"])
@token_required
def add_to_cart(user_id):
    data = request.get_json()
    if not data or not data.get("productId"):
        return jsonify({"error": "productId is required"}), 400

    cart_item = CartItem.from_dict(data, user_id)
    item_dict = cart_item.to_dict()
    item_dict["id"] = f"{user_id}_{data['productId']}"

    result = CosmosService.upsert_item(Config.CARTS_CONTAINER, item_dict)
    CacheService.delete(CacheService.cart_key(user_id))
    return jsonify(result), 201


@cart_bp.route("/<user_id>/<product_id>", methods=["PUT"])
@token_required
def update_cart_item(user_id, product_id):
    data = request.get_json()
    quantity = data.get("quantity", 1)
    item_id = f"{user_id}_{product_id}"

    existing = CosmosService.get_item(Config.CARTS_CONTAINER, item_id, user_id)
    if not existing:
        return jsonify({"error": "Cart item not found"}), 404

    existing["quantity"] = quantity
    result = CosmosService.upsert_item(Config.CARTS_CONTAINER, existing)
    CacheService.delete(CacheService.cart_key(user_id))
    return jsonify(result), 200


@cart_bp.route("/<user_id>/<product_id>", methods=["DELETE"])
@token_required
def remove_from_cart(user_id, product_id):
    item_id = f"{user_id}_{product_id}"
    CosmosService.delete_item(Config.CARTS_CONTAINER, item_id, user_id)
    CacheService.delete(CacheService.cart_key(user_id))
    return jsonify({"message": "Item removed"}), 200


@cart_bp.route("/<user_id>/clear", methods=["DELETE"])
@token_required
def clear_cart(user_id):
    items = CosmosService.query_items(
        Config.CARTS_CONTAINER,
        "SELECT c.id FROM c WHERE c.userId = @userId",
        [{"name": "@userId", "value": user_id}],
        partition_key=user_id,
    )
    for item in items:
        CosmosService.delete_item(Config.CARTS_CONTAINER, item["id"], user_id)
    CacheService.delete(CacheService.cart_key(user_id))
    return jsonify({"message": "Cart cleared"}), 200
