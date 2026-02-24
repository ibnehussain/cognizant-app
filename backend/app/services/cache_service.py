import redis
from flask import current_app
import json
import logging

logger = logging.getLogger(__name__)
_redis_client = None


def get_redis():
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(
            current_app.config["REDIS_URL"],
            decode_responses=True,
            socket_connect_timeout=3,
        )
    return _redis_client


class CacheService:
    PRODUCT_TTL = 300        # 5 minutes
    CART_TTL = 3600          # 1 hour

    @staticmethod
    def get(key: str):
        try:
            r = get_redis()
            value = r.get(key)
            return json.loads(value) if value else None
        except Exception as e:
            logger.warning(f"Redis GET failed for {key}: {e}")
            return None

    @staticmethod
    def set(key: str, value, ttl: int = 300):
        try:
            r = get_redis()
            r.setex(key, ttl, json.dumps(value))
        except Exception as e:
            logger.warning(f"Redis SET failed for {key}: {e}")

    @staticmethod
    def delete(key: str):
        try:
            r = get_redis()
            r.delete(key)
        except Exception as e:
            logger.warning(f"Redis DELETE failed for {key}: {e}")

    @staticmethod
    def products_key(category_id: str) -> str:
        return f"products:category:{category_id}"

    @staticmethod
    def cart_key(user_id: str) -> str:
        return f"cart:{user_id}"
