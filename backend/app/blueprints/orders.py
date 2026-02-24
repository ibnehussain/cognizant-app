from flask import Blueprint, request, jsonify, g
from app.services.cosmos_service import CosmosService
from app.services.payment_service import PaymentService
from app.middleware.auth_middleware import token_required
from app.models.order import Order
from app.core.config import Config
import logging

logger = logging.getLogger(__name__)
orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@orders_bp.route("/checkout", methods=["POST"])
@token_required
def checkout():
    data = request.get_json()
    user_id = g.user_id

    # Fetch cart items from Cosmos DB
    cart_items = CosmosService.query_items(
        Config.CARTS_CONTAINER,
        "SELECT * FROM c WHERE c.userId = @userId",
        [{"name": "@userId", "value": user_id}],
        partition_key=user_id,
    )
    if not cart_items:
        return jsonify({"error": "Cart is empty"}), 400

    total = sum(item["price"] * item["quantity"] for item in cart_items)
    amount_cents = int(total * 100)  # Stripe uses smallest currency unit

    # Create Stripe PaymentIntent
    payment = PaymentService.create_payment_intent(
        amount_cents=amount_cents,
        metadata={"userId": user_id},
    )

    # Save order to Cosmos DB
    order = Order(
        userId=user_id,
        items=cart_items,
        totalAmount=total,
        shippingAddress=data.get("shippingAddress", {}),
        paymentIntentId=payment["payment_intent_id"],
        status="pending_payment",
    )
    order_dict = order.to_dict()
    CosmosService.upsert_item(Config.ORDERS_CONTAINER, order_dict)

    return jsonify({
        "orderId": order.orderId,
        "clientSecret": payment["client_secret"],
        "totalAmount": total,
    }), 201


@orders_bp.route("/confirm/<order_id>", methods=["POST"])
@token_required
def confirm_order(order_id):
    user_id = g.user_id
    order = CosmosService.get_item(Config.ORDERS_CONTAINER, order_id, user_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    order["status"] = "confirmed"
    CosmosService.upsert_item(Config.ORDERS_CONTAINER, order)

    # Clear cart after successful payment
    from app.blueprints.cart import clear_cart
    cart_items = CosmosService.query_items(
        Config.CARTS_CONTAINER,
        "SELECT c.id FROM c WHERE c.userId = @userId",
        [{"name": "@userId", "value": user_id}],
        partition_key=user_id,
    )
    for item in cart_items:
        CosmosService.delete_item(Config.CARTS_CONTAINER, item["id"], user_id)

    return jsonify({"message": "Order confirmed", "orderId": order_id}), 200


@orders_bp.route("/<user_id>", methods=["GET"])
@token_required
def get_orders(user_id):
    orders = CosmosService.query_items(
        Config.ORDERS_CONTAINER,
        "SELECT * FROM c WHERE c.userId = @userId ORDER BY c.createdAt DESC",
        [{"name": "@userId", "value": user_id}],
        partition_key=user_id,
    )
    return jsonify(orders), 200


@orders_bp.route("/<user_id>/<order_id>", methods=["GET"])
@token_required
def get_order(user_id, order_id):
    order = CosmosService.get_item(Config.ORDERS_CONTAINER, order_id, user_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order), 200


@orders_bp.route("/<user_id>/<order_id>/cancel", methods=["POST"])
@token_required
def cancel_order(user_id, order_id):
    order = CosmosService.get_item(Config.ORDERS_CONTAINER, order_id, user_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
    if order["status"] not in ("pending_payment", "confirmed"):
        return jsonify({"error": "Order cannot be cancelled"}), 400

    order["status"] = "cancelled"
    CosmosService.upsert_item(Config.ORDERS_CONTAINER, order)
    return jsonify({"message": "Order cancelled"}), 200
