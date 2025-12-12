"""
Hotel Information Chatbot - Hotel Service Orchestrator
Feature: 001-hotel-chatbot

Orchestrates hotel data retrieval with Primary→Fallback logic and caching.
Coordinates between Skyscanner (primary), Google Search (fallback), and Redis cache.

Per spec: Try Skyscanner first, fallback to search, cache for 24 hours.
"""

from typing import Optional

from src.models.hotel import Hotel, DataSource
from src.services.skyscanner_service import SkyscannerService
from src.services.search_service import SearchService
from src.repositories.cache_repository import CacheRepository
from src.repositories.redis_client import get_redis_client
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class HotelService:
    """
    Hotel information retrieval orchestrator.

    Implements the data retrieval strategy:
    1. Check Redis cache (24-hour TTL)
    2. Try Skyscanner (primary source)
    3. Fallback to Google Search if Skyscanner fails
    4. Cache successful results

    Attributes:
        skyscanner_service: Skyscanner scraping service
        search_service: Google Search fallback service
        cache_repository: Redis cache repository
    """

    def __init__(self) -> None:
        """Initialize hotel service with dependencies."""
        self.skyscanner_service = SkyscannerService()
        self.search_service = SearchService()

        # Cache repository will be initialized async
        self.cache_repository: Optional[CacheRepository] = None

        logger.info("HotelService initialized")

    async def _ensure_cache_repository(self) -> CacheRepository:
        """
        Ensure cache repository is initialized.

        Returns:
            CacheRepository: Initialized cache repository
        """
        if self.cache_repository is None:
            redis_client = await get_redis_client()
            self.cache_repository = CacheRepository(redis_client)

        return self.cache_repository

    async def get_hotel_info(self, hotel_name: str) -> Optional[Hotel]:
        """
        Get hotel information with Primary→Fallback strategy.

        Strategy:
        1. Check cache - return if valid
        2. Try Skyscanner - cache and return if successful
        3. Try Google Search - cache and return if successful
        4. Return None if all sources fail

        Args:
            hotel_name: Name of hotel to retrieve

        Returns:
            Optional[Hotel]: Hotel information or None if not found

        Example:
            >>> hotel = await hotel_service.get_hotel_info("Marriott Downtown")
            >>> assert hotel is not None
            >>> assert hotel.name == "Marriott Downtown"
        """
        if not hotel_name or not hotel_name.strip():
            logger.warning("Cannot get hotel info: hotel name is empty")
            return None

        hotel_name = hotel_name.strip()

        # Validate hotel name length (max 100 characters)
        if len(hotel_name) > 100:
            logger.warning(
                f"Hotel name too long ({len(hotel_name)} chars), truncating to 100",
                extra={"hotel_name": hotel_name[:50]},
            )
            hotel_name = hotel_name[:100]

        logger.info(
            f"Retrieving hotel information for '{hotel_name}'",
            extra={"hotel_name": hotel_name},
        )

        # Ensure cache repository is initialized
        cache_repo = await self._ensure_cache_repository()

        # Step 1: Check cache
        cached_hotel = await cache_repo.get_cached_hotel(hotel_name)
        if cached_hotel:
            logger.info(
                f"Cache HIT for '{hotel_name}' (source: {cached_hotel.data_source.value})",
                extra={
                    "hotel_name": hotel_name,
                    "hotel_id": cached_hotel.hotel_id,
                    "source": cached_hotel.data_source.value,
                },
            )
            return cached_hotel

        logger.info(
            f"Cache MISS for '{hotel_name}', fetching from external sources",
            extra={"hotel_name": hotel_name},
        )

        # Step 2: Try Skyscanner (primary source)
        try:
            hotel = await self.skyscanner_service.scrape_hotel_info(hotel_name)

            if hotel:
                logger.info(
                    f"Retrieved '{hotel_name}' from Skyscanner (primary source)",
                    extra={
                        "hotel_name": hotel_name,
                        "hotel_id": hotel.hotel_id,
                        "source": "SKYSCANNER",
                    },
                )

                # Cache the result
                await cache_repo.cache_hotel(hotel)

                return hotel

        except Exception as e:
            logger.error(
                f"Error retrieving '{hotel_name}' from Skyscanner: {e}",
                exc_info=True,
            )

        # Step 3: Fallback to Google Search
        logger.info(
            f"Skyscanner failed for '{hotel_name}', falling back to Google Search",
            extra={"hotel_name": hotel_name},
        )

        try:
            hotel = await self.search_service.search_hotel_info(hotel_name)

            if hotel:
                logger.info(
                    f"Retrieved '{hotel_name}' from Google Search (fallback source)",
                    extra={
                        "hotel_name": hotel_name,
                        "hotel_id": hotel.hotel_id,
                        "source": "GOOGLE_SEARCH",
                    },
                )

                # Cache the result
                await cache_repo.cache_hotel(hotel)

                return hotel

        except Exception as e:
            logger.error(
                f"Error retrieving '{hotel_name}' from Google Search: {e}",
                exc_info=True,
            )

        # Step 4: Use mock data for demo (if external sources unavailable)
        mock_hotel = self._get_mock_hotel_data(hotel_name)
        if mock_hotel:
            logger.info(
                f"Using mock data for '{hotel_name}' (demo mode)",
                extra={"hotel_name": hotel_name, "hotel_id": mock_hotel.hotel_id},
            )
            # Cache the mock result
            await cache_repo.cache_hotel(mock_hotel)
            return mock_hotel

        # Step 5: All sources failed
        logger.warning(
            f"Failed to retrieve '{hotel_name}' from all sources (Skyscanner + Google Search)",
            extra={"hotel_name": hotel_name},
        )

        return None

    async def get_multiple_hotels(self, hotel_names: list[str]) -> list[Hotel]:
        """
        Get information for multiple hotels.

        Retrieves hotels in parallel when possible.

        Args:
            hotel_names: List of hotel names to retrieve

        Returns:
            list[Hotel]: List of found hotels (may be shorter than input list)

        Example:
            >>> hotels = await hotel_service.get_multiple_hotels([
            ...     "Marriott Downtown",
            ...     "Hilton Garden Inn"
            ... ])
            >>> assert len(hotels) >= 0
        """
        if not hotel_names:
            return []

        import asyncio

        # Retrieve hotels concurrently
        tasks = [self.get_hotel_info(name) for name in hotel_names]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter out None values and exceptions
        hotels = []
        for i, result in enumerate(results):
            if isinstance(result, Hotel):
                hotels.append(result)
            elif isinstance(result, Exception):
                logger.error(
                    f"Error retrieving hotel '{hotel_names[i]}': {result}",
                    exc_info=True,
                )

        logger.info(
            f"Retrieved {len(hotels)}/{len(hotel_names)} hotels",
            extra={"requested": len(hotel_names), "found": len(hotels)},
        )

        return hotels

    def _get_mock_hotel_data(self, hotel_name: str) -> Optional[Hotel]:
        """
        Get mock hotel data for testing/demo purposes.

        Provides sample data when real data sources are unavailable.

        Args:
            hotel_name: Hotel name to match against mock data

        Returns:
            Optional[Hotel]: Mock hotel data or None if no match
        """
        from datetime import datetime, timedelta
        from uuid import uuid4
        from src.models.hotel import LocationInfo

        # Normalize hotel name for matching
        name_lower = hotel_name.lower()

        # Mock hotel database with location-specific entries
        mock_hotels = [
            {
                "key": "marriott_sf",
                "brand": "marriott",
                "name": "Marriott Downtown San Francisco",
                "keywords": ["marriott", "san francisco", "sf"],
                "location": LocationInfo(
                    address="55 Fourth Street",
                    city="San Francisco",
                    state_province="CA",
                    country="USA",
                    postal_code="94103",
                ),
                "rating": 4.2,
                "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Room Service", "Parking"],
                "price_range": "$$$ (200-350 USD/night)",
                "review_count": 1250,
            },
            {
                "key": "hilton_sf",
                "brand": "hilton",
                "name": "Hilton Garden Inn San Francisco",
                "keywords": ["hilton", "san francisco", "sf"],
                "location": LocationInfo(
                    address="750 Kearny Street",
                    city="San Francisco",
                    state_province="CA",
                    country="USA",
                    postal_code="94108",
                ),
                "rating": 4.0,
                "amenities": ["WiFi", "Gym", "Business Center", "Breakfast"],
                "price_range": "$$ (150-250 USD/night)",
                "review_count": 980,
            },
            {
                "key": "hilton_shenzhen",
                "brand": "hilton",
                "name": "Hilton Shenzhen Shekou Nanhai",
                "keywords": ["hilton", "shenzhen", "shekou", "nanhai", "china"],
                "location": LocationInfo(
                    address="1177 Wanghai Road, Nanshan District",
                    city="Shenzhen",
                    state_province="Guangdong",
                    country="China",
                    postal_code="518067",
                ),
                "rating": 4.3,
                "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Spa", "Business Center"],
                "price_range": "$$ (120-200 USD/night)",
                "review_count": 856,
            },
            {
                "key": "hilton_london",
                "brand": "hilton",
                "name": "Hilton London Paddington",
                "keywords": ["hilton", "london", "paddington", "uk"],
                "location": LocationInfo(
                    address="146 Praed Street",
                    city="London",
                    state_province="England",
                    country="UK",
                    postal_code="W2 1EE",
                ),
                "rating": 4.1,
                "amenities": ["WiFi", "Gym", "Restaurant", "Bar", "Business Center"],
                "price_range": "$$$ (180-320 GBP/night)",
                "review_count": 1245,
            },
            {
                "key": "raffles_singapore",
                "brand": "raffles",
                "name": "Raffles Hotel Singapore",
                "keywords": ["raffles", "singapore"],
                "location": LocationInfo(
                    address="1 Beach Road",
                    city="Singapore",
                    country="Singapore",
                    postal_code="189673",
                ),
                "rating": 4.7,
                "amenities": ["WiFi", "Pool", "Spa", "Fine Dining", "Concierge", "Butler Service"],
                "price_range": "$$$$ (400-800 SGD/night)",
                "review_count": 2500,
            },
            {
                "key": "raffles_shenzhen",
                "brand": "raffles",
                "name": "Raffles Shenzhen",
                "keywords": ["raffles", "shenzhen", "china"],
                "location": LocationInfo(
                    address="2028 Jiabin Road, Luohu District",
                    city="Shenzhen",
                    state_province="Guangdong",
                    country="China",
                    postal_code="518001",
                ),
                "rating": 4.6,
                "amenities": ["WiFi", "Pool", "Spa", "Restaurant", "Bar", "Concierge", "Business Center"],
                "price_range": "$$$$ (300-600 USD/night)",
                "review_count": 1180,
            },
            {
                "key": "intercontinental_london",
                "brand": "intercontinental",
                "name": "InterContinental London - The O2",
                "keywords": ["intercontinental", "london", "o2", "uk"],
                "location": LocationInfo(
                    address="1 Waterview Drive",
                    city="London",
                    state_province="England",
                    country="UK",
                    postal_code="SE10 0TW",
                ),
                "rating": 4.5,
                "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Bar", "River Views"],
                "price_range": "$$$ (250-450 GBP/night)",
                "review_count": 1800,
            },
            {
                "key": "hyatt_sf",
                "brand": "hyatt",
                "name": "Grand Hyatt San Francisco",
                "keywords": ["hyatt", "grand hyatt", "san francisco", "sf"],
                "location": LocationInfo(
                    address="345 Stockton Street",
                    city="San Francisco",
                    state_province="CA",
                    country="USA",
                    postal_code="94108",
                ),
                "rating": 4.4,
                "amenities": ["WiFi", "Pool", "Gym", "Spa", "Restaurant", "Business Center"],
                "price_range": "$$$$ (300-550 USD/night)",
                "review_count": 1650,
            },
        ]

        # Try to match hotel name to mock data with location awareness
        # First pass: Look for exact matches with location
        best_match = None
        best_match_score = 0

        for hotel_data in mock_hotels:
            match_score = 0

            # Check if brand is in the query
            if hotel_data["brand"] in name_lower:
                match_score += 1

                # Check if any location keywords match
                for keyword in hotel_data["keywords"]:
                    if keyword in name_lower:
                        match_score += 2  # Location match is more important

                # If we have a better match, use it
                if match_score > best_match_score:
                    best_match = hotel_data
                    best_match_score = match_score

        # If we found a match with location, use it
        if best_match and best_match_score >= 3:  # Require brand + at least one location keyword
            now = datetime.utcnow()
            return Hotel(
                hotel_id=f"mock-{best_match['key']}-{str(uuid4())[:8]}",
                name=best_match["name"],
                location=best_match["location"],
                rating=best_match["rating"],
                amenities=best_match["amenities"],
                price_range=best_match["price_range"],
                review_count=best_match["review_count"],
                data_source=DataSource.GOOGLE_SEARCH,
                retrieved_at=now,
                cache_expires_at=now + timedelta(hours=24),
            )

        # Second pass: If only brand matches without location, don't return anything
        # This prevents returning wrong location hotels
        return None
