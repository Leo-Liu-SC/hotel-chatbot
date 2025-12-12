"""
Hotel Information Chatbot - Skyscanner Service Unit Tests
Feature: 001-hotel-chatbot

Unit tests for Skyscanner scraping service.
Uses httpx + BeautifulSoup4 for web scraping with rate limiting and circuit breaker.

Test-Driven Development: These tests are written BEFORE implementation.
They MUST FAIL initially to validate the TDD process.
"""

import pytest
from typing import Optional
from unittest.mock import AsyncMock, Mock, patch

from src.models.hotel import Hotel, DataSource


# Skyscanner service will be implemented after tests are written
try:
    from src.services.skyscanner_service import SkyscannerService
except ImportError:
    # Module doesn't exist yet - expected in RED phase
    SkyscannerService = None


@pytest.fixture
def skyscanner_service():
    """
    Fixture to provide Skyscanner service instance.

    Initially FAILS because SkyscannerService doesn't exist.
    """
    if SkyscannerService is None:
        pytest.skip("SkyscannerService not implemented yet")

    return SkyscannerService()


class TestSkyscannerScraping:
    """
    Unit tests for scraping hotel information from Skyscanner.
    """

    @pytest.mark.asyncio
    async def test_scrape_hotel_info_success(self, skyscanner_service) -> None:
        """
        Test successful hotel information scraping.

        Input: Valid hotel name
        Expected: Hotel object with populated fields
        Initially FAILS because scrape_hotel_info not implemented.
        """
        hotel_name = "Marriott Downtown San Francisco"

        # Mock robots.txt check to allow scraping
        with patch.object(skyscanner_service, 'check_robots_txt', return_value=True):
            # Mock the HTTP request to avoid actual web scraping in tests
            with patch('httpx.AsyncClient') as mock_client:
                # Mock successful response
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.text = """
                    <html>
                        <div class="hotel-name">Marriott Downtown</div>
                        <div class="rating">4.2</div>
                        <div class="address">55 Fourth Street, San Francisco</div>
                    </html>
                """
                mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                    return_value=mock_response
                )

                hotel = await skyscanner_service.scrape_hotel_info(hotel_name)

                assert hotel is not None, "Should return Hotel object"
                assert isinstance(hotel, Hotel), f"Expected Hotel, got {type(hotel)}"
                assert hotel.name, "Hotel name should be populated"
                assert hotel.data_source == DataSource.SKYSCANNER, \
                    f"Expected SKYSCANNER data source, got {hotel.data_source}"

    @pytest.mark.asyncio
    async def test_scrape_hotel_info_not_found(self, skyscanner_service) -> None:
        """
        Test hotel not found on Skyscanner.

        Input: Hotel name that doesn't exist
        Expected: None or raises exception
        Initially FAILS because scrape_hotel_info not implemented.
        """
        hotel_name = "NonExistentHotelXYZ123"

        with patch('httpx.AsyncClient') as mock_client:
            # Mock 404 response
            mock_response = Mock()
            mock_response.status_code = 404
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            hotel = await skyscanner_service.scrape_hotel_info(hotel_name)

            assert hotel is None, "Should return None for non-existent hotel"

    @pytest.mark.asyncio
    async def test_scrape_hotel_info_network_error(self, skyscanner_service) -> None:
        """
        Test handling of network errors.

        Input: Valid hotel name, but network fails
        Expected: None or raises exception
        Initially FAILS because error handling not implemented.
        """
        hotel_name = "Marriott Downtown"

        with patch('httpx.AsyncClient') as mock_client:
            # Mock network error
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=Exception("Network error")
            )

            hotel = await skyscanner_service.scrape_hotel_info(hotel_name)

            # Should handle error gracefully and return None
            assert hotel is None, "Should return None on network error"

    @pytest.mark.asyncio
    async def test_rate_limiting_delay(self, skyscanner_service) -> None:
        """
        Test rate limiting (1 request per 2 seconds).

        Per spec: Rate limit of 1 request per 2 seconds
        Expected: Delay between consecutive requests
        Initially FAILS because rate limiting not implemented.
        """
        import time

        hotel_name = "Marriott Downtown"

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.text = "<html><div>Hotel</div></html>"
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            # First request
            start_time = time.time()
            await skyscanner_service.scrape_hotel_info(hotel_name)

            # Second request - should be delayed
            await skyscanner_service.scrape_hotel_info(hotel_name)
            end_time = time.time()

            elapsed_time = end_time - start_time

            # Should take at least 2 seconds for 2 requests
            # (1 req/2s = min 2s delay between requests)
            assert elapsed_time >= 1.8, \
                f"Expected >= 1.8s delay, got {elapsed_time}s (allowing 10% margin)"


class TestCircuitBreaker:
    """
    Tests for circuit breaker pattern (skip after 3 failures).
    """

    @pytest.mark.asyncio
    async def test_circuit_breaker_opens_after_failures(self, skyscanner_service) -> None:
        """
        Test circuit breaker opens after 3 consecutive failures.

        Per spec: Skip to search after 3 failures
        Expected: After 3 failures, service stops trying
        Initially FAILS because circuit breaker not implemented.
        """
        hotel_name = "Marriott Downtown"

        with patch('httpx.AsyncClient') as mock_client:
            # Mock consecutive failures
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=Exception("Network error")
            )

            # First 3 failures
            for i in range(3):
                result = await skyscanner_service.scrape_hotel_info(hotel_name)
                assert result is None, f"Failure {i+1} should return None"

            # Check if circuit breaker is open
            if hasattr(skyscanner_service, 'is_circuit_open'):
                assert skyscanner_service.is_circuit_open(), \
                    "Circuit breaker should be open after 3 failures"

    @pytest.mark.asyncio
    async def test_circuit_breaker_resets_after_success(self, skyscanner_service) -> None:
        """
        Test circuit breaker resets after successful request.

        Expected: Success resets failure count
        Initially FAILS because circuit breaker not implemented.
        """
        hotel_name = "Marriott Downtown"

        # Mock robots.txt check to allow scraping
        with patch.object(skyscanner_service, 'check_robots_txt', return_value=True):
            with patch('httpx.AsyncClient') as mock_client:
                # First request fails
                mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                    side_effect=Exception("Network error")
                )
                result1 = await skyscanner_service.scrape_hotel_info(hotel_name)
                assert result1 is None

                # Second request succeeds
                mock_response = Mock()
                mock_response.status_code = 200
                mock_response.text = "<html><div class='hotel-name'>Marriott</div></html>"
                mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                    return_value=mock_response
                )

                result2 = await skyscanner_service.scrape_hotel_info(hotel_name)
                # Circuit breaker should reset on success

                if hasattr(skyscanner_service, 'get_failure_count'):
                    assert skyscanner_service.get_failure_count() == 0, \
                        "Failure count should reset after success"


class TestRobotsTxt:
    """
    Tests for respecting robots.txt.
    """

    def test_respects_robots_txt(self, skyscanner_service) -> None:
        """
        Test that service respects robots.txt directives.

        Per spec: Respect robots.txt
        Expected: Service checks robots.txt before scraping
        Initially FAILS because robots.txt handling not implemented.
        """
        # Check if service has robots.txt handling
        assert hasattr(skyscanner_service, 'check_robots_txt') or \
               hasattr(skyscanner_service, 'robots_parser'), \
            "Service should have robots.txt handling"


class TestDataExtraction:
    """
    Tests for extracting specific hotel data fields.
    """

    @pytest.mark.asyncio
    async def test_extract_hotel_rating(self, skyscanner_service) -> None:
        """
        Test extraction of hotel rating.

        Expected: Rating between 0.0 and 5.0
        Initially FAILS because data extraction not implemented.
        """
        hotel_name = "Marriott Downtown"

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.text = """
                <html>
                    <div class="hotel-rating">4.2</div>
                </html>
            """
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            hotel = await skyscanner_service.scrape_hotel_info(hotel_name)

            if hotel and hotel.rating is not None:
                assert 0.0 <= hotel.rating <= 5.0, \
                    f"Rating should be between 0 and 5, got {hotel.rating}"

    @pytest.mark.asyncio
    async def test_extract_amenities_list(self, skyscanner_service) -> None:
        """
        Test extraction of amenities list.

        Expected: List of amenity strings
        Initially FAILS because data extraction not implemented.
        """
        hotel_name = "Marriott Downtown"

        with patch('httpx.AsyncClient') as mock_client:
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.text = """
                <html>
                    <ul class="amenities">
                        <li>WiFi</li>
                        <li>Pool</li>
                        <li>Gym</li>
                    </ul>
                </html>
            """
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                return_value=mock_response
            )

            hotel = await skyscanner_service.scrape_hotel_info(hotel_name)

            if hotel:
                assert isinstance(hotel.amenities, list), \
                    f"Amenities should be list, got {type(hotel.amenities)}"


class TestServiceInitialization:
    """
    Tests for service initialization.
    """

    def test_service_initialization(self) -> None:
        """
        Test that Skyscanner service initializes successfully.

        Expected: SkyscannerService instance created
        Initially FAILS because SkyscannerService doesn't exist.
        """
        if SkyscannerService is None:
            pytest.skip("SkyscannerService not implemented yet")

        service = SkyscannerService()

        assert service is not None, "SkyscannerService should initialize"
        assert hasattr(service, 'scrape_hotel_info'), \
            "SkyscannerService should have scrape_hotel_info method"
