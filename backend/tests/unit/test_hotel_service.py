"""
Hotel Information Chatbot - Hotel Service Unit Tests
Feature: 001-hotel-chatbot

Unit tests for hotel service that orchestrates data retrieval.
Focuses on error handling for User Story 4.
"""

import pytest
from unittest.mock import AsyncMock, patch

from src.models.hotel import Hotel, DataSource


try:
    from src.services.hotel_service import HotelService
except ImportError:
    HotelService = None


@pytest.fixture
def hotel_service():
    """
    Fixture to provide Hotel service instance.
    """
    if HotelService is None:
        pytest.skip("HotelService not implemented yet")

    return HotelService()


class TestHotelNotFound:
    """
    Tests for hotel not found scenarios (User Story 4).
    """

    @pytest.mark.asyncio
    async def test_get_hotel_info_returns_none_when_not_found(self, hotel_service) -> None:
        """
        Test that get_hotel_info returns None when hotel not found.

        Expected: Returns None when both Skyscanner and Google Search fail
        User Story 4: Handle information unavailability
        """
        hotel_name = "NonExistentHotel12345"

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_search.search_hotel_info = AsyncMock(return_value=None)

                with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                    mock_cache_repo = AsyncMock()
                    mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                    mock_cache_ensure.return_value = mock_cache_repo

                    result = await hotel_service.get_hotel_info(hotel_name)

                    assert result is None, "Should return None when hotel not found in all sources"

    @pytest.mark.asyncio
    async def test_get_hotel_info_handles_empty_name(self, hotel_service) -> None:
        """
        Test that empty hotel name returns None.

        Expected: Returns None for empty string
        User Story 4: Edge case handling
        """
        result = await hotel_service.get_hotel_info("")

        assert result is None, "Should return None for empty hotel name"

    @pytest.mark.asyncio
    async def test_get_hotel_info_handles_whitespace_only_name(self, hotel_service) -> None:
        """
        Test that whitespace-only hotel name returns None.

        Expected: Returns None for whitespace
        User Story 4: Edge case handling
        """
        result = await hotel_service.get_hotel_info("   ")

        assert result is None, "Should return None for whitespace-only hotel name"

    @pytest.mark.asyncio
    async def test_get_hotel_info_handles_very_long_name(self, hotel_service) -> None:
        """
        Test that very long hotel names are handled gracefully.

        Expected: Truncates to 100 chars and processes
        User Story 4: Edge case handling
        """
        long_name = "A" * 150  # 150 characters

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_search.search_hotel_info = AsyncMock(return_value=None)

                with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                    mock_cache_repo = AsyncMock()
                    mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                    mock_cache_ensure.return_value = mock_cache_repo

                    # Should not crash, should truncate
                    result = await hotel_service.get_hotel_info(long_name)

                    # Verify it called services with truncated name (100 chars)
                    assert mock_skyscanner.scrape_hotel_info.called
                    call_args = mock_skyscanner.scrape_hotel_info.call_args[0][0]
                    assert len(call_args) <= 100, "Should truncate to 100 characters"

    @pytest.mark.asyncio
    async def test_get_hotel_info_handles_special_characters(self, hotel_service) -> None:
        """
        Test that hotel names with special characters are handled.

        Expected: Processes without crashing
        User Story 4: Edge case handling
        """
        special_name = "Hotel@#$%^&*()_+{}[]|\\:;<>?,./"

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_search.search_hotel_info = AsyncMock(return_value=None)

                with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                    mock_cache_repo = AsyncMock()
                    mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                    mock_cache_ensure.return_value = mock_cache_repo

                    # Should not crash
                    result = await hotel_service.get_hotel_info(special_name)

                    assert result is None or isinstance(result, Hotel), \
                        "Should handle special characters gracefully"


class TestPartialHotelData:
    """
    Tests for handling hotels with partial/missing data.
    """

    @pytest.mark.asyncio
    async def test_hotel_with_missing_rating(self, hotel_service) -> None:
        """
        Test that hotel with missing rating is handled.

        Expected: Hotel returned with rating=None
        User Story 4: Handle partial data
        """
        hotel_name = "TestHotel"

        # Create hotel with missing rating
        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="test-001",
            name="TestHotel",
            data_source=DataSource.SKYSCANNER,
            rating=None  # Missing rating
        )

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=mock_hotel)

            with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                mock_cache_repo = AsyncMock()
                mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                mock_cache_repo.cache_hotel = AsyncMock()
                mock_cache_ensure.return_value = mock_cache_repo

                result = await hotel_service.get_hotel_info(hotel_name)

                assert result is not None, "Should return hotel even with missing rating"
                assert result.rating is None, "Rating should be None"

    @pytest.mark.asyncio
    async def test_hotel_with_missing_amenities(self, hotel_service) -> None:
        """
        Test that hotel with missing amenities is handled.

        Expected: Hotel returned with empty amenities list
        User Story 4: Handle partial data
        """
        hotel_name = "TestHotel"

        # Create hotel with no amenities
        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="test-001",
            name="TestHotel",
            data_source=DataSource.GOOGLE_SEARCH,
            amenities=[]  # No amenities
        )

        with patch.object(hotel_service, 'search_service') as mock_search:
            mock_search.search_hotel_info = AsyncMock(return_value=mock_hotel)

            with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
                mock_skyscanner.scrape_hotel_info = AsyncMock(return_value=None)

                with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                    mock_cache_repo = AsyncMock()
                    mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                    mock_cache_repo.cache_hotel = AsyncMock()
                    mock_cache_ensure.return_value = mock_cache_repo

                    result = await hotel_service.get_hotel_info(hotel_name)

                    assert result is not None, "Should return hotel even with no amenities"
                    assert result.amenities == [], "Amenities should be empty list"


class TestServiceErrors:
    """
    Tests for handling service errors gracefully.
    """

    @pytest.mark.asyncio
    async def test_get_hotel_info_handles_skyscanner_exception(self, hotel_service) -> None:
        """
        Test that Skyscanner exceptions are caught and fallback is used.

        Expected: Falls back to Google Search when Skyscanner raises exception
        User Story 4: Graceful error handling
        """
        hotel_name = "TestHotel"

        mock_hotel_from_search = Hotel.create_with_cache_expiry(
            hotel_id="test-001",
            name="TestHotel",
            data_source=DataSource.GOOGLE_SEARCH
        )

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            # Skyscanner raises exception
            mock_skyscanner.scrape_hotel_info = AsyncMock(side_effect=Exception("Connection error"))

            with patch.object(hotel_service, 'search_service') as mock_search:
                # Search service succeeds
                mock_search.search_hotel_info = AsyncMock(return_value=mock_hotel_from_search)

                with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                    mock_cache_repo = AsyncMock()
                    mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                    mock_cache_repo.cache_hotel = AsyncMock()
                    mock_cache_ensure.return_value = mock_cache_repo

                    result = await hotel_service.get_hotel_info(hotel_name)

                    # Should successfully fall back to search
                    assert result is not None, "Should return hotel from fallback source"
                    assert result.data_source == DataSource.GOOGLE_SEARCH, \
                        "Should use Google Search as fallback"

    @pytest.mark.asyncio
    async def test_get_hotel_info_handles_both_services_failing(self, hotel_service) -> None:
        """
        Test that both services failing returns None.

        Expected: Returns None when both services raise exceptions
        User Story 4: Graceful error handling
        """
        hotel_name = "TestHotel"

        with patch.object(hotel_service, 'skyscanner_service') as mock_skyscanner:
            mock_skyscanner.scrape_hotel_info = AsyncMock(side_effect=Exception("Skyscanner error"))

            with patch.object(hotel_service, 'search_service') as mock_search:
                mock_search.search_hotel_info = AsyncMock(side_effect=Exception("Search error"))

                with patch.object(hotel_service, '_ensure_cache_repository') as mock_cache_ensure:
                    mock_cache_repo = AsyncMock()
                    mock_cache_repo.get_cached_hotel = AsyncMock(return_value=None)
                    mock_cache_ensure.return_value = mock_cache_repo

                    result = await hotel_service.get_hotel_info(hotel_name)

                    assert result is None, "Should return None when all sources fail"
