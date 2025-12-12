"""
Hotel Information Chatbot - Google Search Service
Feature: 001-hotel-chatbot

Fallback service using Google Custom Search API for hotel information.
Used when Skyscanner fails or hotel is not found.

Per spec: Free tier 100 queries/day, cache results for 24 hours.
"""

import os
from typing import Optional
import httpx

from src.models.hotel import Hotel, DataSource, LocationInfo
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SearchService:
    """
    Google Custom Search API service for hotel information fallback.

    Implements:
    - Google Custom Search API integration
    - 100 queries/day limit tracking
    - Graceful degradation when quota exceeded
    - Structured data extraction from search results

    Attributes:
        api_key: Google Custom Search API key
        search_engine_id: Custom Search Engine ID
        queries_today: Count of queries made today (simplified tracking)
        max_daily_queries: Maximum queries per day (100 for free tier)
    """

    def __init__(self) -> None:
        """Initialize Google Search service with API credentials."""
        self.api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
        self.search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")

        # Simple daily quota tracking (in production, use Redis with daily reset)
        self.queries_today: int = 0
        self.max_daily_queries: int = 100

        if not self.api_key or not self.search_engine_id:
            logger.warning(
                "Google Search API credentials not configured. "
                "Set GOOGLE_SEARCH_API_KEY and GOOGLE_SEARCH_ENGINE_ID environment variables."
            )
        else:
            logger.info("SearchService initialized with Google Custom Search API")

    async def search_hotel_info(self, hotel_name: str) -> Optional[Hotel]:
        """
        Search for hotel information using Google Custom Search API.

        Args:
            hotel_name: Name of hotel to search for

        Returns:
            Optional[Hotel]: Hotel object if found, None otherwise

        Note:
            Query format: "[Hotel Name] hotel [location] amenities reviews"
            Extracts structured data from search snippets.
        """
        # Check if API is configured
        if not self.api_key or not self.search_engine_id:
            logger.warning(
                f"Cannot search for '{hotel_name}': Google Search API not configured"
            )
            return None

        # Check daily quota
        if self.queries_today >= self.max_daily_queries:
            logger.warning(
                f"Daily quota exceeded ({self.queries_today}/{self.max_daily_queries}). "
                f"Cannot search for '{hotel_name}'"
            )
            return None

        try:
            # Build search query
            search_query = f'"{hotel_name}" hotel amenities reviews'

            # Google Custom Search API endpoint
            url = "https://www.googleapis.com/customsearch/v1"

            params = {
                "key": self.api_key,
                "cx": self.search_engine_id,
                "q": search_query,
                "num": 3,  # Get top 3 results
            }

            logger.info(f"Searching Google for '{hotel_name}'")

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)

                if response.status_code != 200:
                    logger.error(
                        f"Google Search API returned status {response.status_code} "
                        f"for '{hotel_name}'"
                    )
                    return None

                data = response.json()

                # Increment quota counter
                self.queries_today += 1
                logger.debug(
                    f"Google Search quota: {self.queries_today}/{self.max_daily_queries}"
                )

                # Parse search results
                hotel = self._parse_search_results(data, hotel_name)

                if hotel:
                    logger.info(
                        f"Found hotel '{hotel_name}' via Google Search",
                        extra={"hotel_id": hotel.hotel_id},
                    )
                else:
                    logger.info(f"Hotel '{hotel_name}' not found in Google Search results")

                return hotel

        except httpx.TimeoutException:
            logger.error(f"Timeout searching Google for '{hotel_name}'")
            return None

        except httpx.RequestError as e:
            logger.error(
                f"Network error searching Google for '{hotel_name}': {e}",
                exc_info=True,
            )
            return None

        except Exception as e:
            logger.error(
                f"Unexpected error searching Google for '{hotel_name}': {e}",
                exc_info=True,
            )
            return None

    def _parse_search_results(
        self, data: dict, hotel_name: str
    ) -> Optional[Hotel]:
        """
        Parse Google Search API results into Hotel object.

        Args:
            data: Google Search API response JSON
            hotel_name: Original hotel name searched

        Returns:
            Optional[Hotel]: Parsed hotel data or None

        Note:
            Extracts information from:
            - Search result titles
            - Snippets (descriptions)
            - Structured data if available
        """
        try:
            items = data.get("items", [])

            if not items:
                return None

            # Use first result as primary source
            first_result = items[0]

            # Extract title and snippet
            title = first_result.get("title", hotel_name)
            snippet = first_result.get("snippet", "")
            link = first_result.get("link", "")

            # Clean up title (remove " - Google Search" etc.)
            name = title.split(" - ")[0].split(" | ")[0].strip()

            # Try to extract location from snippet
            location = None
            location_keywords = ["located", "address", "located at", "in"]
            for keyword in location_keywords:
                if keyword in snippet.lower():
                    # Simple extraction (in production, use NER)
                    parts = snippet.split(keyword)
                    if len(parts) > 1:
                        location_text = parts[1].split(".")[0].strip()
                        location = LocationInfo(address=location_text[:100])
                        break

            # Try to extract rating from snippet
            rating = None
            import re

            rating_pattern = r'(\d+\.?\d*)\s*(?:out of|/)\s*5|(\d+\.?\d*)\s*stars?'
            rating_match = re.search(rating_pattern, snippet, re.IGNORECASE)
            if rating_match:
                try:
                    rating_str = rating_match.group(1) or rating_match.group(2)
                    rating = float(rating_str)
                    if rating > 5.0:
                        rating = 5.0
                except (ValueError, AttributeError):
                    pass

            # Try to extract amenities from snippet
            amenities = []
            amenity_keywords = [
                "wifi",
                "pool",
                "gym",
                "fitness",
                "spa",
                "restaurant",
                "bar",
                "parking",
                "breakfast",
                "room service",
            ]

            snippet_lower = snippet.lower()
            for amenity in amenity_keywords:
                if amenity in snippet_lower:
                    amenities.append(amenity.title())

            # Try to extract price range
            price_range = None
            price_pattern = r'\$+\s*\(?\$?\d+[-–]?\d*\)?'
            price_match = re.search(price_pattern, snippet)
            if price_match:
                price_range = price_match.group(0)

            # Generate hotel ID from name
            hotel_id = name.lower().replace(" ", "-").replace("'", "")[:50]

            # Create hotel object
            hotel = Hotel.create_with_cache_expiry(
                hotel_id=hotel_id,
                name=name,
                data_source=DataSource.GOOGLE_SEARCH,
                location=location,
                amenities=amenities,
                price_range=price_range,
                rating=rating,
            )

            return hotel

        except Exception as e:
            logger.error(f"Error parsing search results: {e}", exc_info=True)
            return None
