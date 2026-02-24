import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Flask
    DEBUG = os.getenv("FLASK_DEBUG", "false").lower() == "true"
    SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production")

    # Azure Cosmos DB
    COSMOS_ENDPOINT = os.getenv("COSMOS_ENDPOINT", "https://localhost:8081/")
    COSMOS_KEY = os.getenv("COSMOS_KEY", "")
    COSMOS_DATABASE = os.getenv("COSMOS_DATABASE", "ecommerce-db")

    # Containers
    PRODUCTS_CONTAINER = "products"
    USERS_CONTAINER = "users"
    CARTS_CONTAINER = "carts"
    ORDERS_CONTAINER = "orders"

    # Redis
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")

    # JWT
    JWT_EXPIRY_HOURS = int(os.getenv("JWT_EXPIRY_HOURS", 24))
    ALGORITHM = "HS256"

    # Stripe
    STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET = os.getenv("STRIPE_WEBHOOK_SECRET", "")

    # Azure Storage
    AZURE_STORAGE_CONNECTION = os.getenv("AZURE_STORAGE_CONNECTION", "")
    BLOB_CONTAINER = os.getenv("BLOB_CONTAINER", "product-images")

    # CORS
    ALLOWED_ORIGINS = os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:5500,http://127.0.0.1:5500"
    ).split(",")
