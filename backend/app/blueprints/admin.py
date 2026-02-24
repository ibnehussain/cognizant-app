from flask import Blueprint, request, jsonify
from app.services.cosmos_service import CosmosService
from app.middleware.auth_middleware import admin_required
from app.core.config import Config

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/orders", methods=["GET"])
@admin_required
def get_all_orders():
    status = request.args.get("status")
    query = "SELECT * FROM c"
    params = []
    if status:
        query += " WHERE c.status = @status"
        params.append({"name": "@status", "value": status})
    orders = CosmosService.query_items(Config.ORDERS_CONTAINER, query, params)
    return jsonify(orders), 200


@admin_bp.route("/orders/<order_id>/status", methods=["PUT"])
@admin_required
def update_order_status(order_id):
    data = request.get_json()
    new_status = data.get("status")
    user_id = data.get("userId")
    if not new_status or not user_id:
        return jsonify({"error": "status and userId are required"}), 400

    order = CosmosService.get_item(Config.ORDERS_CONTAINER, order_id, user_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    order["status"] = new_status
    CosmosService.upsert_item(Config.ORDERS_CONTAINER, order)
    return jsonify({"message": f"Order status updated to {new_status}"}), 200


@admin_bp.route("/users", methods=["GET"])
@admin_required
def get_all_users():
    users = CosmosService.query_items(
        Config.USERS_CONTAINER, "SELECT c.id, c.email, c.name, c.role FROM c", []
    )
    return jsonify(users), 200


@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def dashboard():
    total_orders = CosmosService.query_items(
        Config.ORDERS_CONTAINER, "SELECT VALUE COUNT(1) FROM c", []
    )
    total_products = CosmosService.query_items(
        Config.PRODUCTS_CONTAINER, "SELECT VALUE COUNT(1) FROM c", []
    )
    return jsonify({
        "totalOrders": total_orders[0] if total_orders else 0,
        "totalProducts": total_products[0] if total_products else 0,
    }), 200
