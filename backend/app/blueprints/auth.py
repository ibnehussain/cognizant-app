from flask import Blueprint, request, jsonify
from app.services.cosmos_service import CosmosService
from app.core.config import Config
from app.core.security import hash_password, verify_password, create_token
from app.models.user import User
import uuid

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email and password are required"}), 400

    # Check if user exists
    existing = CosmosService.query_items(
        Config.USERS_CONTAINER,
        "SELECT * FROM c WHERE c.email = @email",
        [{"name": "@email", "value": data["email"]}],
    )
    if existing:
        return jsonify({"error": "Email already registered"}), 409

    user_id = str(uuid.uuid4())
    user = User(
        id=user_id,
        userId=user_id,
        email=data["email"],
        passwordHash=hash_password(data["password"]),
        name=data.get("name", ""),
    )
    CosmosService.upsert_item(Config.USERS_CONTAINER, user.to_dict())
    token = create_token(user.userId, user.email)
    return jsonify({"token": token, "userId": user.userId, "name": user.name}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data or not data.get("email") or not data.get("password"):
        return jsonify({"error": "Email and password are required"}), 400

    users = CosmosService.query_items(
        Config.USERS_CONTAINER,
        "SELECT * FROM c WHERE c.email = @email",
        [{"name": "@email", "value": data["email"]}],
    )
    if not users:
        return jsonify({"error": "Invalid credentials"}), 401

    user = users[0]
    if not verify_password(data["password"], user["passwordHash"]):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_token(user["userId"], user["email"])
    return jsonify({
        "token": token,
        "userId": user["userId"],
        "name": user.get("name", ""),
        "role": user.get("role", "customer"),
    }), 200


@auth_bp.route("/profile", methods=["GET"])
def get_profile():
    from app.middleware.auth_middleware import token_required
    from flask import g
    # inline protection for simplicity
    from flask import request as req
    from app.core.security import decode_token
    token = req.headers.get("Authorization", "").replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        return jsonify({"error": "Unauthorized"}), 401

    user = CosmosService.get_item(
        Config.USERS_CONTAINER, payload["sub"], payload["sub"]
    )
    if not user:
        return jsonify({"error": "User not found"}), 404

    user.pop("passwordHash", None)
    return jsonify(user), 200
