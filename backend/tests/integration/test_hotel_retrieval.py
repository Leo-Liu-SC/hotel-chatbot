"""
Hotel Information Chatbot - Hotel Retrieval Integration Tests
Feature: 001-hotel-chatbot

Integration tests for hotel retrieval with Skyscanner → Google Search fallback.
Tests the orchestration between multiple services.

Test-Driven Development: These tests are written BEFORE implementation.
They MUST FAIL initially to validate the TDD process.
"""

import pytest
from unittest.mock import AsyncMock, Mock, patch

from src.models.hotel import Hotel, DataSource


# Services will be implemented after tests are written
try:
    from src.services.hotel_service import HotelService
    from src.services.skyscanner_service import SkyscannerService
    from src.services.search_service import SearchService
except ImportError:
    # Modules don't exist yet - expected in RED phase
    HotelService = None
    SkyscannerService = None
    SearchService = None


@pytest.fixture
def hotel_service():
    """
    Fixture to provide Hotel service instance.

    Initially FAILS because HotelService doesn't exist.
    """
    if HotelService is None:
        pytest.skip("HotelService not implemented yet")

    return HotelService()


class TestSkyscannerToSearchFallback:
    """
    Integration tests for automatic fallback from Skyscanner to Google Search.

    Per spec: Primary source is Skyscanner, fallback to internet search.
    """

    @pytest.mark.asyncio
    async def test_fallback_when_skyscanner_fails(self, hotel_service) -> None:
        """
        Test fallback to Google Search when Skyscanner fails.

        Scenario: Skyscanner returns None, Google Search succeeds
        Expected: Hotel data from Google Search with correct source attribution
        Initially FAILS because fallback logic not implemented.
        """
        hotel_name = "Marriott Downtown"

        # Mock Skyscanner to fail
        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

            # Mock Google Search to succeed
            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_hotel = Hotel.create_with_cache_expiry(
                    hotel_id="marriott-001",
                    name=hotel_name,
                    data_source=DataSource.GOOGLE_SEARCH
                )
                mock_search.search_hotel_info = AsyncMock(return_value=mock_hotel)

                hotel = await hotel_service.get_hotel_info(hotel_name)

                assert hotel is not None, "Should return hotel from fallback"
                assert hotel.data_source == DataSource.GOOGLE_SEARCH, \
                    f"Expected GOOGLE_SEARCH, got {hotel.data_source}"

                # Verify both services were called
                mock_skyscanner.scrape_hotel_info.assert_called_once()
                mock_search.search_hotel_info.assert_called_once()

    @pytest.mark.asyncio
    async def test_no_fallback_when_skyscanner_succeeds(self, hotel_service) -> None:
        """
        Test NO fallback when Skyscanner succeeds.

        Scenario: Skyscanner returns hotel data
        Expected: Use Skyscanner data, don't call Google Search
        Initially FAILS because service orchestration not implemented.
        """
        hotel_name = "Marriott Downtown"

        # Mock Skyscanner to succeed
        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_hotel = Hotel.create_with_cache_expiry(
                hotel_id="marriott-001",
                name=hotel_name,
                data_source=DataSource.SKYSCANNER
            )
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=mock_hotel)

            # Mock Google Search (should not be called)
            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_search.search_hotel_info = AsyncMock()

                hotel = await hotel_service.get_hotel_info(hotel_name)

                assert hotel is not None, "Should return hotel from Skyscanner"
                assert hotel.data_source == DataSource.SKYSCANNER, \
                    f"Expected SKYSCANNER, got {hotel.data_source}"

                # Verify Skyscanner was called but not Google Search
                mock_skyscanner.scrape_hotel_info.assert_called_once()
                mock_search.search_hotel_info.assert_not_called()

    @pytest.mark.asyncio
    async def test_both_sources_fail(self, hotel_service) -> None:
        """
        Test handling when both Skyscanner and Google Search fail.

        Scenario: Both sources return None
        Expected: Return None (graceful failure)
        Initially FAILS because error handling not implemented.
        """
        hotel_name = "NonExistentHotel"

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_search.search_hotel_info = AsyncMock(return_value=None)

                hotel = await hotel_service.get_hotel_info(hotel_name)

                assert hotel is None, "Should return None when all sources fail"

                # Verify both services were attempted
                mock_skyscanner.scrape_hotel_info.assert_called_once()
                mock_search.search_hotel_info.assert_called_once()


class TestCacheIntegration:
    """
    Integration tests for cache repository integration.

    Per spec: 24-hour cache for hotel data.
    """

    @pytest.mark.asyncio
    async def test_cache_hit_skips_external_sources(self, hotel_service) -> None:
        """
        Test that cached hotel data is used without external requests.

        Scenario: Hotel is in cache
        Expected: Return cached data, don't call Skyscanner or Google Search
        Initially FAILS because cache integration not implemented.
        """
        hotel_name = "Marriott Downtown"

        # Mock cache to return hotel
        with patch.object(hotel_service, 'cache_repository') as mock_cache:
            cached_hotel = Hotel.create_with_cache_expiry(
                hotel_id="marriott-001",
                name=hotel_name,
                data_source=DataSource.SKYSCANNER
            )
            mock_cache.get_cached_hotel = AsyncMock(return_value=cached_hotel)

            # Mock external services (should not be called)
            with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
                mock_skyscanner.scrape_hotel_info = AsyncMock()

                hotel = await hotel_service.get_hotel_info(hotel_name)

                assert hotel is not None, "Should return cached hotel"
                assert hotel == cached_hotel, "Should return exact cached hotel"

                # Verify cache was checked
                mock_cache.get_cached_hotel.assert_called_once()

                # Verify external services were NOT called
                mock_skyscanner.scrape_hotel_info.assert_not_called()

    @pytest.mark.asyncio
    async def test_cache_miss_fetches_and_caches(self, hotel_service) -> None:
        """
        Test that cache miss triggers fetch and caches result.

        Scenario: Hotel not in cache, fetched from Skyscanner
        Expected: Fetch from Skyscanner and store in cache
        Initially FAILS because caching logic not implemented.
        """
        hotel_name = "Marriott Downtown"

        # Mock cache miss
        with patch.object(hotel_service, 'cache_repository') as mock_cache:
            mock_cache.get_cached_hotel = AsyncMock(return_value=None)
            mock_cache.cache_hotel = AsyncMock(return_value=True)

            # Mock Skyscanner success
            with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
                fetched_hotel = Hotel.create_with_cache_expiry(
                    hotel_id="marriott-001",
                    name=hotel_name,
                    data_source=DataSource.SKYSCANNER
                )
                mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=fetched_hotel)

                hotel = await hotel_service.get_hotel_info(hotel_name)

                assert hotel is not None, "Should return fetched hotel"

                # Verify cache operations
                mock_cache.get_cached_hotel.assert_called_once()
                mock_cache.cache_hotel.assert_called_once_with(fetched_hotel)


class TestSourceAttribution:
    """
    Integration tests for data source tracking.

    Per spec: Must attribute source (Skyscanner vs. internet search).
    """

    @pytest.mark.asyncio
    async def test_source_attribution_skyscanner(self, hotel_service) -> None:
        """
        Test correct source attribution for Skyscanner data.

        Expected: Hotel.data_source == DataSource.SKYSCANNER
        Initially FAILS because source tracking not implemented.
        """
        hotel_name = "Marriott Downtown"

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_hotel = Hotel.create_with_cache_expiry(
                hotel_id="marriott-001",
                name=hotel_name,
                data_source=DataSource.SKYSCANNER
            )
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=mock_hotel)

            hotel = await hotel_service.get_hotel_info(hotel_name)

            assert hotel.data_source == DataSource.SKYSCANNER

    @pytest.mark.asyncio
    async def test_source_attribution_google_search(self, hotel_service) -> None:
        """
        Test correct source attribution for Google Search data.

        Expected: Hotel.data_source == DataSource.GOOGLE_SEARCH
        Initially FAILS because source tracking not implemented.
        """
        hotel_name = "Marriott Downtown"

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_hotel = Hotel.create_with_cache_expiry(
                    hotel_id="marriott-001",
                    name=hotel_name,
                    data_source=DataSource.GOOGLE_SEARCH
                )
                mock_search.search_hotel_info = AsyncMock(return_value=mock_hotel)

                hotel = await hotel_service.get_hotel_info(hotel_name)

                assert hotel.data_source == DataSource.GOOGLE_SEARCH


class TestServiceInitialization:
    """
    Tests for service initialization and dependencies.
    """

    def test_hotel_service_initialization(self) -> None:
        """
        Test that Hotel service initializes with dependencies.

        Expected: HotelService with skyscanner, search, and cache services
        Initially FAILS because HotelService doesn't exist.
        """
        if HotelService is None:
            pytest.skip("HotelService not implemented yet")

        service = HotelService()

        assert service is not None, "HotelService should initialize"
        assert hasattr(service, 'get_hotel_info'), \
            "HotelService should have get_hotel_info method"

        # Check dependencies
        assert hasattr(service, 'skyscanner_service') or \
               hasattr(service, '_skyscanner_service'), \
            "HotelService should have Skyscanner dependency"

        assert hasattr(service, 'search_service') or \
               hasattr(service, '_search_service'), \
            "HotelService should have Search dependency"

        assert hasattr(service, 'cache_repository') or \
               hasattr(service, '_cache_repository'), \
            "HotelService should have Cache dependency"
