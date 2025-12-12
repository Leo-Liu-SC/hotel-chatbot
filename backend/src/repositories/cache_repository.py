"""
Hotel Information Chatbot - Cache Repository
Feature: 001-hotel-chatbot

Manages hotel data caching in Redis with 24-hour expiry.
"""

import json
import os
from typing import Optional

from src.models.hotel import Hotel
from src.repositories.redis_client import RedisClient
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class CacheRepository:
    """
    Repository for managing hotel data cache in Redis.

    Hotel data is cached for 24 hours to reduce external API calls
    and improve response times.

    Key pattern: hotel_cache:{hotel_name_normalized}

    Attributes:
        redis_client: Redis client instance
        cache_ttl: Time-to-live for cache entries in seconds (default: 86400)
    """

    def __init__(self, redis_client: RedisClient) -> None:
        """
        Initialize cache repository.

        Args:
            redis_client: Connected Redis client instance
        """
        self.redis_client = redis_client
        self.cache_ttl = int(os.getenv("SKYSCANNER_CACHE_TTL", "86400"))

    @staticmethod
    def normalize_hotel_name(hotel_name: str) -> str:
        """
        Normalize hotel name for cache key.

        Converts to lowercase and removes extra whitespace for consistent
        cache key generation.

        Args:
            hotel_name: Raw hotel name

        Returns:
            str: Normalized hotel name
        """
        return " ".join(hotel_name.lower().strip().split())

    def _get_key(self, hotel_name: str) -> str:
        """
        Generate Redis key for hotel cache.

        Args:
            hotel_name: Hotel name (will be normalized)

        Returns:
            str: Redis cache key
        """
        normalized = self.normalize_hotel_name(hotel_name)
        return f"hotel_cache:{normalized}"

    async def cache_hotel(self, hotel: Hotel) -> bool:
        """
        Cache hotel data in Redis.

        Args:
            hotel: Hotel object to cache

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            key = self._get_key(hotel.name)
            value = hotel.model_dump_json()

            success = await self.redis_client.set_with_ttl(
                key, value, self.cache_ttl
            )

            if success:
                logger.info(
                    f"Cached hotel '{hotel.name}'",
                    extra={
                        "hotel_name": hotel.name,
                        "hotel_id": hotel.hotel_id,
                        "data_source": hotel.data_source.value,
                    },
                )
            else:
                logger.error(f"Failed to cache hotel '{hotel.name}'")

            return success

        except Exception as e:
            logger.error(
                f"Error caching hotel '{hotel.name}': {e}",
                exc_info=True,
            )
            return False

    async def get_cached_hotel(self, hotel_name: str) -> Optional[Hotel]:
        """
        Retrieve cached hotel data from Redis.

        Validates that cached data has not expired based on cache_expires_at.

        Args:
            hotel_name: Hotel name to retrieve

        Returns:
            Optional[Hotel]: Hotel object if found and valid, None otherwise
        """
        try:
            key = self._get_key(hotel_name)
            value = await self.redis_client.get(key)

            if not value:
                logger.debug(f"Hotel '{hotel_name}' not found in cache")
                return None

            # Deserialize JSON to Hotel object
            hotel_dict = json.loads(value)
            hotel = Hotel(**hotel_dict)

            # Validate cache expiry
            if not hotel.is_cache_valid():
                logger.info(
                    f"Cached hotel '{hotel_name}' has expired, removing from cache"
                )
                await self.delete_cached_hotel(hotel_name)
                return None

            logger.debug(
                f"Retrieved cached hotel '{hotel_name}'",
                extra={
                    "hotel_name": hotel.name,
                    "hotel_id": hotel.hotel_id,
                    "data_source": hotel.data_source.value,
                },
            )

            return hotel

        except json.JSONDecodeError as e:
            logger.error(
                f"Error deserializing cached hotel '{hotel_name}': {e}",
                exc_info=True,
            )
            # Delete corrupted cache entry
            await self.delete_cached_hotel(hotel_name)
            return None
        except Exception as e:
            logger.error(
                f"Error retrieving cached hotel '{hotel_name}': {e}",
                exc_info=True,
            )
            return None

    async def delete_cached_hotel(self, hotel_name: str) -> bool:
        """
        Delete a hotel from cache.

        Args:
            hotel_name: Hotel name to delete

        Returns:
            bool: True if deleted, False otherwise
        """
        try:
            key = self._get_key(hotel_name)
            success = await self.redis_client.delete(key)

            if success:
                logger.info(
                    f"Deleted cached hotel '{hotel_name}'",
                    extra={"hotel_name": hotel_name},
                )
            else:
                logger.debug(
                    f"Hotel '{hotel_name}' not found in cache for deletion"
                )

            return success

        except Exception as e:
            logger.error(
                f"Error deleting cached hotel '{hotel_name}': {e}",
                exc_info=True,
            )
            return False

    async def hotel_is_cached(self, hotel_name: str) -> bool:
        """
        Check if a hotel is cached in Redis.

        Args:
            hotel_name: Hotel name to check

        Returns:
            bool: True if hotel is cached, False otherwise
        """
        try:
            key = self._get_key(hotel_name)
            exists = await self.redis_client.exists(key)

            logger.debug(
                f"Hotel '{hotel_name}' cache existence check: {exists}",
                extra={"hotel_name": hotel_name},
            )

            return exists

        except Exception as e:
            logger.error(
                f"Error checking cached hotel '{hotel_name}': {e}",
                exc_info=True,
            )
            return False

    async def get_or_fetch_hotel(
        self, hotel_name: str, fetch_func
    ) -> Optional[Hotel]:
        """
        Get hotel from cache or fetch from external source.

        If hotel is not cached or cache is invalid, calls fetch_func
        to retrieve fresh data and caches it.

        Args:
            hotel_name: Hotel name to retrieve
            fetch_func: Async function to fetch hotel data if not cached
                       Should return Optional[Hotel]

        Returns:
            Optional[Hotel]: Hotel object if found, None otherwise
        """
        # Check cache first
        cached_hotel = await self.get_cached_hotel(hotel_name)
        if cached_hotel:
            logger.info(
                f"Cache hit for hotel '{hotel_name}'",
                extra={"hotel_name": hotel_name},
            )
            return cached_hotel

        # Cache miss - fetch from external source
        logger.info(
            f"Cache miss for hotel '{hotel_name}', fetching from external source",
            extra={"hotel_name": hotel_name},
        )

        try:
            hotel = await fetch_func(hotel_name)

            if hotel:
                # Cache the fetched data
                await self.cache_hotel(hotel)
                logger.info(
                    f"Fetched and cached hotel '{hotel_name}'",
                    extra={"hotel_name": hotel_name},
                )
            else:
                logger.warning(
                    f"Failed to fetch hotel '{hotel_name}' from external source"
                )

            return hotel

        except Exception as e:
            logger.error(
                f"Error fetching hotel '{hotel_name}': {e}",
                exc_info=True,
            )
            return None

    async def invalidate_hotel_cache(self, hotel_name: str) -> bool:
        """
        Invalidate cached hotel data by deleting it.

        Useful when hotel data is known to be stale or incorrect.

        Args:
            hotel_name: Hotel name to invalidate

        Returns:
            bool: True if invalidated, False otherwise
        """
        logger.info(
            f"Invalidating cache for hotel '{hotel_name}'",
            extra={"hotel_name": hotel_name},
        )
        return await self.delete_cached_hotel(hotel_name)

    async def cache_multiple_hotels(self, hotels: list[Hotel]) -> int:
        """
        Cache multiple hotels in Redis.

        Args:
            hotels: List of Hotel objects to cache

        Returns:
            int: Number of hotels successfully cached
        """
        cached_count = 0

        for hotel in hotels:
            success = await self.cache_hotel(hotel)
            if success:
                cached_count += 1

        logger.info(
            f"Cached {cached_count}/{len(hotels)} hotels",
            extra={"total": len(hotels), "cached": cached_count},
        )

        return cached_count
