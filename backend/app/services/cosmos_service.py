from azure.cosmos import CosmosClient, exceptions
from app.core.config import Config
import logging

logger = logging.getLogger(__name__)


class CosmosService:
    # ✅ Singleton — never recreate per request
    _client: CosmosClient = None

    @classmethod
    def get_client(cls) -> CosmosClient:
        if cls._client is None:
            cls._client = CosmosClient(
                url=Config.COSMOS_ENDPOINT,
                credential=Config.COSMOS_KEY,
                preferred_locations=["East US", "West US"],
            )
        return cls._client

    @classmethod
    def get_container(cls, container_name: str):
        client = cls.get_client()
        db = client.get_database_client(Config.COSMOS_DATABASE)
        return db.get_container_client(container_name)

    @classmethod
    def upsert_item(cls, container_name: str, item: dict):
        try:
            container = cls.get_container(container_name)
            return container.upsert_item(item)
        except exceptions.CosmosHttpResponseError as e:
            if e.status_code == 429:
                retry_after = e.headers.get("x-ms-retry-after-ms", 1000)
                logger.warning(f"Cosmos DB rate limited. Retry after {retry_after}ms")
            else:
                logger.error(f"Cosmos DB error [{e.status_code}]: {e.message}")
            raise

    @classmethod
    def query_items(cls, container_name: str, query: str,
                    parameters: list, partition_key: str = None):
        """Always pass partition_key to minimize cross-partition queries."""
        try:
            container = cls.get_container(container_name)
            kwargs = {"query": query, "parameters": parameters}
            if partition_key:
                kwargs["partition_key"] = partition_key
            return list(container.query_items(**kwargs))
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Query failed [{e.status_code}]: {e.message}")
            raise

    @classmethod
    def get_item(cls, container_name: str, item_id: str, partition_key: str):
        try:
            container = cls.get_container(container_name)
            return container.read_item(item=item_id, partition_key=partition_key)
        except exceptions.CosmosResourceNotFoundError:
            return None
        except exceptions.CosmosHttpResponseError as e:
            logger.error(f"Read error [{e.status_code}]: {e.message}")
            raise

    @classmethod
    def delete_item(cls, container_name: str, item_id: str, partition_key: str):
        try:
            container = cls.get_container(container_name)
            container.delete_item(item=item_id, partition_key=partition_key)
        except exceptions.CosmosResourceNotFoundError:
            logger.warning(f"Item {item_id} not found in {container_name}")
            raise
