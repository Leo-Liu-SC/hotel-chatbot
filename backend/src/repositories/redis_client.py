"""
Hotel Information Chatbot - Redis Connection Manager
Feature: 001-hotel-chatbot

Provides Redis connection management with connection pooling,
error handling, and async support for FastAPI.
"""

import os
from typing import Optional
import redis.asyncio as redis
from redis.asyncio import Redis, ConnectionPool
from redis.exceptions import RedisError, ConnectionError, TimeoutError

from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class RedisClient:
    """
    Redis connection manager with connection pooling and error handling.

    Provides async Redis operations for session storage and caching.
    Implements singleton pattern to ensure single connection pool.
    """

    _instance: Optional["RedisClient"] = None
    _pool: Optional[ConnectionPool] = None
    _client: Optional[Redis] = None

    def __new__(cls) -> "RedisClient":
        """
        Singleton pattern to ensure single connection pool.

        Returns:
            RedisClient: Single instance of RedisClient
        """
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """Initialize Redis connection manager."""
        if not hasattr(self, "_initialized"):
            self._initialized = True
            self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
            self._is_connected = False

    async def connect(self) -> None:
        """
        Establish connection to Redis with connection pooling.

        Raises:
            ConnectionError: If unable to connect to Redis
        """
        if self._is_connected and self._client:
            logger.info("Redis client already connected")
            return

        try:
            logger.info(f"Connecting to Redis at {self.redis_url}")

            # Create connection pool
            self._pool = ConnectionPool.from_url(
                self.redis_url,
                decode_responses=True,
                max_connections=10,
                socket_timeout=5,
                socket_connect_timeout=5,
                retry_on_timeout=True,
            )

            # Create Redis client from pool
            self._client = Redis(connection_pool=self._pool)

            # Test connection
            await self._client.ping()

            self._is_connected = True
            logger.info("Successfully connected to Redis")

        except (ConnectionError, TimeoutError) as e:
            logger.error(f"Failed to connect to Redis: {e}", exc_info=True)
            raise ConnectionError(f"Unable to connect to Redis at {self.redis_url}") from e
        except Exception as e:
            logger.error(f"Unexpected error connecting to Redis: {e}", exc_info=True)
            raise

    async def disconnect(self) -> None:
        """
        Close Redis connection and cleanup resources.
        """
        if self._client:
            try:
                await self._client.aclose()
                logger.info("Redis client disconnected")
            except Exception as e:
                logger.error(f"Error disconnecting from Redis: {e}", exc_info=True)
            finally:
                self._client = None
                self._is_connected = False

        if self._pool:
            try:
                await self._pool.aclose()
                logger.info("Redis connection pool closed")
            except Exception as e:
                logger.error(f"Error closing Redis pool: {e}", exc_info=True)
            finally:
                self._pool = None

    def get_client(self) -> Redis:
        """
        Get the Redis client instance.

        Returns:
            Redis: Async Redis client

        Raises:
            RuntimeError: If client is not connected
        """
        if not self._is_connected or not self._client:
            raise RuntimeError(
                "Redis client is not connected. Call connect() first."
            )
        return self._client

    async def health_check(self) -> bool:
        """
        Check if Redis connection is healthy.

        Returns:
            bool: True if connection is healthy, False otherwise
        """
        try:
            if not self._client:
                return False
            await self._client.ping()
            return True
        except RedisError as e:
            logger.warning(f"Redis health check failed: {e}")
            return False

    async def set_with_ttl(
        self, key: str, value: str, ttl_seconds: int
    ) -> bool:
        """
        Set a key-value pair with TTL (Time To Live).

        Args:
            key: Redis key
            value: String value to store
            ttl_seconds: Expiration time in seconds

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            client = self.get_client()
            await client.setex(key, ttl_seconds, value)
            logger.debug(f"Set key '{key}' with TTL {ttl_seconds}s")
            return True
        except RedisError as e:
            logger.error(f"Error setting key '{key}': {e}", exc_info=True)
            return False

    async def get(self, key: str) -> Optional[str]:
        """
        Get value for a key.

        Args:
            key: Redis key

        Returns:
            Optional[str]: Value if key exists, None otherwise
        """
        try:
            client = self.get_client()
            value = await client.get(key)
            logger.debug(f"Retrieved key '{key}': {'found' if value else 'not found'}")
            return value
        except RedisError as e:
            logger.error(f"Error getting key '{key}': {e}", exc_info=True)
            return None

    async def delete(self, key: str) -> bool:
        """
        Delete a key.

        Args:
            key: Redis key to delete

        Returns:
            bool: True if key was deleted, False otherwise
        """
        try:
            client = self.get_client()
            result = await client.delete(key)
            logger.debug(f"Deleted key '{key}': {result > 0}")
            return result > 0
        except RedisError as e:
            logger.error(f"Error deleting key '{key}': {e}", exc_info=True)
            return False

    async def exists(self, key: str) -> bool:
        """
        Check if a key exists.

        Args:
            key: Redis key

        Returns:
            bool: True if key exists, False otherwise
        """
        try:
            client = self.get_client()
            result = await client.exists(key)
            return result > 0
        except RedisError as e:
            logger.error(f"Error checking key '{key}': {e}", exc_info=True)
            return False


# Global instance
_redis_client: Optional[RedisClient] = None


async def get_redis_client() -> RedisClient:
    """
    Get or create the global Redis client instance.

    This is a FastAPI dependency that can be injected into routes.

    Returns:
        RedisClient: Connected Redis client

    Example:
        >>> @app.get("/")
        >>> async def route(redis: RedisClient = Depends(get_redis_client)):
        >>>     await redis.set_with_ttl("key", "value", 60)
    """
    global _redis_client

    if _redis_client is None:
        _redis_client = RedisClient()
        await _redis_client.connect()

    return _redis_client


async def close_redis_client() -> None:
    """
    Close the global Redis client connection.

    This should be called during application shutdown.
    """
    global _redis_client

    if _redis_client:
        await _redis_client.disconnect()
        _redis_client = None
