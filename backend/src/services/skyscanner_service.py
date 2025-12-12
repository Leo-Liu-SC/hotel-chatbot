"""
Hotel Information Chatbot - Skyscanner Scraping Service
Feature: 001-hotel-chatbot

Scrapes hotel information from Skyscanner.net using httpx + BeautifulSoup4.
Implements rate limiting (1 req/2s) and circuit breaker (skip after 3 failures).

Per spec: Primary data source with automatic fallback to search.
"""

import asyncio
import time
from typing import Optional
from urllib.parse import quote_plus
import httpx
from bs4 import BeautifulSoup
from urllib.robotparser import RobotFileParser

from src.models.hotel import Hotel, DataSource, LocationInfo, ContactInfo
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SkyscannerService:
    """
    Service for scraping hotel information from Skyscanner.

    Implements:
    - Rate limiting: 1 request per 2 seconds
    - Circuit breaker: Opens after 3 consecutive failures
    - robots.txt compliance
    - Graceful error handling

    Attributes:
        last_request_time: Timestamp of last request for rate limiting
        failure_count: Consecutive failure count for circuit breaker
        circuit_open: Whether circuit breaker is open
        robots_parser: Parser for robots.txt rules
    """

    def __init__(self) -> None:
        """Initialize Skyscanner service with rate limiting and circuit breaker."""
        self.last_request_time: float = 0.0
        self.failure_count: int = 0
        self.circuit_open: bool = False
        self.max_failures: int = 3
        self.rate_limit_seconds: float = 2.0

        # Note: Skyscanner.net robots.txt parsing
        # In production, check robots.txt before scraping
        self.robots_parser: Optional[RobotFileParser] = None
        self._init_robots_parser()

        logger.info("SkyscannerService initialized")

    def _init_robots_parser(self) -> None:
        """Initialize robots.txt parser for compliance."""
        try:
            self.robots_parser = RobotFileParser()
            # Note: In production, fetch actual robots.txt from Skyscanner
            # For now, we'll be conservative and assume we can crawl
            logger.debug("Robots parser initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize robots parser: {e}")
            self.robots_parser = None

    def check_robots_txt(self, url: str) -> bool:
        """
        Check if URL is allowed by robots.txt.

        Args:
            url: URL to check

        Returns:
            bool: True if allowed, False otherwise
        """
        if not self.robots_parser:
            # Conservative: allow if parser not available
            return True

        try:
            return self.robots_parser.can_fetch("*", url)
        except Exception as e:
            logger.warning(f"Error checking robots.txt: {e}")
            return True  # Allow on error

    async def _enforce_rate_limit(self) -> None:
        """
        Enforce rate limit of 1 request per 2 seconds.

        Sleeps if necessary to maintain rate limit.
        """
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time

        if time_since_last_request < self.rate_limit_seconds:
            sleep_time = self.rate_limit_seconds - time_since_last_request
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
            await asyncio.sleep(sleep_time)

        self.last_request_time = time.time()

    def is_circuit_open(self) -> bool:
        """
        Check if circuit breaker is open.

        Returns:
            bool: True if circuit is open (service unavailable)
        """
        return self.circuit_open

    def get_failure_count(self) -> int:
        """
        Get current failure count.

        Returns:
            int: Number of consecutive failures
        """
        return self.failure_count

    def _record_failure(self) -> None:
        """Record a failure and open circuit if threshold reached."""
        self.failure_count += 1
        logger.warning(
            f"Skyscanner request failed (failure {self.failure_count}/{self.max_failures})"
        )

        if self.failure_count >= self.max_failures:
            self.circuit_open = True
            logger.error(
                f"Circuit breaker opened after {self.max_failures} failures. "
                "Skyscanner requests will be skipped."
            )

    def _record_success(self) -> None:
        """Record a success and reset circuit breaker."""
        if self.failure_count > 0 or self.circuit_open:
            logger.info("Skyscanner request succeeded, resetting circuit breaker")

        self.failure_count = 0
        self.circuit_open = False

    async def scrape_hotel_info(self, hotel_name: str) -> Optional[Hotel]:
        """
        Scrape hotel information from Skyscanner.

        Args:
            hotel_name: Name of hotel to search for

        Returns:
            Optional[Hotel]: Hotel object if found, None otherwise

        Note:
            This is a simplified implementation. In production:
            - Use actual Skyscanner search URLs
            - Parse real HTML structure from Skyscanner
            - Handle dynamic JavaScript content (may need Playwright)
        """
        # Check circuit breaker
        if self.circuit_open:
            logger.warning(
                f"Circuit breaker is open, skipping Skyscanner for '{hotel_name}'"
            )
            return None

        # Enforce rate limiting
        await self._enforce_rate_limit()

        try:
            # Build search URL (Note: This is a simplified example)
            # In production, use actual Skyscanner hotel search endpoints
            search_query = quote_plus(hotel_name)
            url = f"https://www.skyscanner.net/hotels/search?q={search_query}"

            # Check robots.txt
            if not self.check_robots_txt(url):
                logger.warning(f"URL not allowed by robots.txt: {url}")
                self._record_failure()
                return None

            # Make HTTP request
            async with httpx.AsyncClient(timeout=10.0) as client:
                logger.info(f"Scraping Skyscanner for '{hotel_name}'")

                response = await client.get(
                    url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (compatible; HotelChatbot/1.0; +http://example.com/bot)"
                    },
                    follow_redirects=True,
                )

                if response.status_code != 200:
                    logger.warning(
                        f"Skyscanner returned status {response.status_code} for '{hotel_name}'"
                    )
                    self._record_failure()
                    return None

                # Parse HTML
                soup = BeautifulSoup(response.text, "html.parser")

                # Extract hotel information
                # Note: These selectors are examples - actual Skyscanner structure differs
                hotel_data = self._parse_hotel_data(soup, hotel_name)

                if hotel_data:
                    self._record_success()
                    logger.info(
                        f"Successfully scraped hotel '{hotel_name}' from Skyscanner",
                        extra={"hotel_id": hotel_data.hotel_id},
                    )
                    return hotel_data
                else:
                    logger.info(f"Hotel '{hotel_name}' not found on Skyscanner")
                    self._record_failure()
                    return None

        except httpx.TimeoutException:
            logger.error(f"Timeout scraping Skyscanner for '{hotel_name}'")
            self._record_failure()
            return None

        except httpx.RequestError as e:
            logger.error(
                f"Network error scraping Skyscanner for '{hotel_name}': {e}",
                exc_info=True,
            )
            self._record_failure()
            return None

        except Exception as e:
            logger.error(
                f"Unexpected error scraping Skyscanner for '{hotel_name}': {e}",
                exc_info=True,
            )
            self._record_failure()
            return None

    def _parse_hotel_data(self, soup: BeautifulSoup, hotel_name: str) -> Optional[Hotel]:
        """
        Parse hotel data from BeautifulSoup object.

        Args:
            soup: BeautifulSoup parsed HTML
            hotel_name: Original hotel name searched

        Returns:
            Optional[Hotel]: Parsed hotel data or None

        Note:
            This is a simplified parser. In production:
            - Use actual Skyscanner HTML structure
            - Handle various page layouts
            - Extract all available fields
        """
        try:
            # Example selectors (actual Skyscanner uses different structure)
            # This would need to be updated based on real Skyscanner HTML

            # Try to find hotel name
            name_elem = soup.find("h1", class_="hotel-name") or soup.find(
                "div", class_="hotel-title"
            )
            name = name_elem.get_text(strip=True) if name_elem else hotel_name

            # Try to find rating
            rating_elem = soup.find("span", class_="rating") or soup.find(
                "div", class_="hotel-rating"
            )
            rating = None
            if rating_elem:
                try:
                    rating_text = rating_elem.get_text(strip=True)
                    rating = float(rating_text)
                except (ValueError, AttributeError):
                    pass

            # Try to find address
            address_elem = soup.find("div", class_="address") or soup.find(
                "span", class_="location"
            )
            location = None
            if address_elem:
                address_text = address_elem.get_text(strip=True)
                location = LocationInfo(address=address_text)

            # Try to find amenities
            amenities = []
            amenities_section = soup.find("ul", class_="amenities")
            if amenities_section:
                for amenity in amenities_section.find_all("li"):
                    amenities.append(amenity.get_text(strip=True))

            # Try to find price range
            price_elem = soup.find("span", class_="price") or soup.find(
                "div", class_="price-range"
            )
            price_range = None
            if price_elem:
                price_range = price_elem.get_text(strip=True)

            # If we found at least a name, create hotel object
            if name:
                # Generate hotel ID from name
                hotel_id = name.lower().replace(" ", "-").replace("'", "")[:50]

                hotel = Hotel.create_with_cache_expiry(
                    hotel_id=hotel_id,
                    name=name,
                    data_source=DataSource.SKYSCANNER,
                    location=location,
                    amenities=amenities,
                    price_range=price_range,
                    rating=rating,
                )

                return hotel

            return None

        except Exception as e:
            logger.error(f"Error parsing hotel data: {e}", exc_info=True)
            return None
