"""
Hotel Information Chatbot - Hotel Data Model
Feature: 001-hotel-chatbot

Represents information about a specific hotel property.
"""

from datetime import datetime, timedelta
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class DataSource(str, Enum):
    """
    Origin of hotel information.

    Indicates where the hotel data was retrieved from.
    """

    SKYSCANNER = "SKYSCANNER"
    """Data from Skyscanner.net (primary source)"""

    GOOGLE_SEARCH = "GOOGLE_SEARCH"
    """Data from Google Custom Search API (fallback)"""

    UNKNOWN = "UNKNOWN"
    """Data source unknown or unavailable"""


class LocationInfo(BaseModel):
    """
    Structured address information for a hotel.

    All fields are optional as data may be incomplete from sources.
    """

    address: Optional[str] = Field(
        None,
        description="Street address",
    )

    city: Optional[str] = Field(
        None,
        description="City name",
    )

    state_province: Optional[str] = Field(
        None,
        description="State or province",
    )

    country: Optional[str] = Field(
        None,
        description="Country name",
    )

    postal_code: Optional[str] = Field(
        None,
        description="Postal/ZIP code",
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "address": "55 Fourth Street",
                "city": "San Francisco",
                "state_province": "CA",
                "country": "USA",
                "postal_code": "94103",
            }
        }


class ContactInfo(BaseModel):
    """
    Contact details for a hotel.

    All fields are optional as data may be incomplete from sources.
    """

    phone: Optional[str] = Field(
        None,
        description="Phone number",
    )

    email: Optional[str] = Field(
        None,
        description="Email address",
    )

    website: Optional[str] = Field(
        None,
        description="Hotel website URL",
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "phone": "+1-415-896-1600",
                "email": "info@marriott-sf.com",
                "website": "https://marriott.com/sf-downtown",
            }
        }


class Hotel(BaseModel):
    """
    Represents information about a specific hotel property.

    This model captures hotel details retrieved from Skyscanner or
    internet search sources, along with metadata about the data source
    and caching information.

    Attributes:
        hotel_id: Unique identifier
        name: Official hotel name (required)
        location: Structured address information
        amenities: List of available amenities
        price_range: Textual price indicator
        rating: Average user rating (0.0-5.0)
        review_count: Number of reviews
        contact_info: Contact details
        data_source: Origin of information
        retrieved_at: When data was fetched
        cache_expires_at: When cached data expires

    Example:
        >>> hotel = Hotel(
        ...     hotel_id="marriott-downtown-sf-001",
        ...     name="Marriott Downtown San Francisco",
        ...     location=LocationInfo(
        ...         address="55 Fourth Street",
        ...         city="San Francisco",
        ...         state_province="CA",
        ...         country="USA",
        ...         postal_code="94103"
        ...     ),
        ...     amenities=["WiFi", "Pool", "Gym"],
        ...     rating=4.2,
        ...     data_source=DataSource.SKYSCANNER
        ... )
    """

    hotel_id: str = Field(
        ...,
        description="Unique identifier",
    )

    name: str = Field(
        ...,
        description="Official hotel name",
        min_length=1,
    )

    location: Optional[LocationInfo] = Field(
        None,
        description="Structured address information",
    )

    amenities: List[str] = Field(
        default_factory=list,
        description="List of available amenities",
    )

    price_range: Optional[str] = Field(
        None,
        description="Textual price indicator (e.g., '$$$ (200-350 USD/night)')",
    )

    rating: Optional[float] = Field(
        None,
        description="Average user rating",
        ge=0.0,
        le=5.0,
    )

    review_count: Optional[int] = Field(
        None,
        description="Number of reviews",
        ge=0,
    )

    contact_info: Optional[ContactInfo] = Field(
        None,
        description="Contact details",
    )

    data_source: DataSource = Field(
        ...,
        description="Origin of information",
    )

    retrieved_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="When data was fetched",
    )

    cache_expires_at: datetime = Field(
        ...,
        description="When cached data expires (24 hours from retrieval)",
    )

    @field_validator("name")
    @classmethod
    def validate_name_not_empty(cls, v: str) -> str:
        """
        Validate that name is not empty after stripping whitespace.

        Args:
            v: Name value to validate

        Returns:
            str: Validated name

        Raises:
            ValueError: If name is empty after stripping
        """
        if not v.strip():
            raise ValueError("Hotel name cannot be empty")
        return v.strip()

    @field_validator("amenities")
    @classmethod
    def validate_amenities(cls, v: List[str]) -> List[str]:
        """
        Validate and clean amenity names.

        Args:
            v: List of amenities

        Returns:
            List[str]: Cleaned list of amenities

        Raises:
            ValueError: If any amenity name is empty
        """
        cleaned = []
        for amenity in v:
            if not amenity.strip():
                raise ValueError("Amenity names cannot be empty")
            cleaned.append(amenity.strip())
        return cleaned

    @field_validator("cache_expires_at")
    @classmethod
    def validate_cache_expiry(cls, v: datetime, info) -> datetime:
        """
        Validate that cache expiry is within 24 hours of retrieval.

        Args:
            v: Cache expiry datetime
            info: Validation info containing other field values

        Returns:
            datetime: Validated cache expiry

        Raises:
            ValueError: If expiry exceeds 24 hours from retrieval
        """
        retrieved_at = info.data.get("retrieved_at")
        if retrieved_at:
            max_expiry = retrieved_at + timedelta(hours=24)
            if v > max_expiry:
                raise ValueError("Cache expiry must be within 24 hours of retrieval")
        return v

    @classmethod
    def create_with_cache_expiry(
        cls,
        hotel_id: str,
        name: str,
        data_source: DataSource,
        location: Optional[LocationInfo] = None,
        amenities: Optional[List[str]] = None,
        price_range: Optional[str] = None,
        rating: Optional[float] = None,
        review_count: Optional[int] = None,
        contact_info: Optional[ContactInfo] = None,
    ) -> "Hotel":
        """
        Create a Hotel instance with automatic cache expiry calculation.

        Args:
            hotel_id: Unique identifier
            name: Official hotel name
            data_source: Origin of information
            location: Structured address information
            amenities: List of available amenities
            price_range: Textual price indicator
            rating: Average user rating
            review_count: Number of reviews
            contact_info: Contact details

        Returns:
            Hotel: Hotel instance with cache expiry set to 24 hours from now
        """
        retrieved_at = datetime.utcnow()
        cache_expires_at = retrieved_at + timedelta(hours=24)

        return cls(
            hotel_id=hotel_id,
            name=name,
            location=location,
            amenities=amenities or [],
            price_range=price_range,
            rating=rating,
            review_count=review_count,
            contact_info=contact_info,
            data_source=data_source,
            retrieved_at=retrieved_at,
            cache_expires_at=cache_expires_at,
        )

    def is_cache_valid(self) -> bool:
        """
        Check if cached data is still valid.

        Returns:
            bool: True if cache has not expired, False otherwise
        """
        return datetime.utcnow() < self.cache_expires_at

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "hotel_id": "marriott-downtown-sf-001",
                "name": "Marriott Downtown San Francisco",
                "location": {
                    "address": "55 Fourth Street",
                    "city": "San Francisco",
                    "state_province": "CA",
                    "country": "USA",
                    "postal_code": "94103",
                },
                "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Room Service"],
                "price_range": "$$$ (200-350 USD/night)",
                "rating": 4.2,
                "review_count": 1547,
                "contact_info": {
                    "phone": "+1-415-896-1600",
                    "email": "info@marriott-sf.com",
                    "website": "https://marriott.com/sf-downtown",
                },
                "data_source": "SKYSCANNER",
                "retrieved_at": "2025-11-29T10:15:35Z",
                "cache_expires_at": "2025-11-30T10:15:35Z",
            }
        }


class HotelSummary(BaseModel):
    """
    Simplified hotel information for API responses.

    Used in chat responses to provide hotel overview without full details.
    """

    hotel_id: str = Field(
        ...,
        description="Unique identifier",
    )

    name: str = Field(
        ...,
        description="Hotel name",
    )

    location_summary: Optional[str] = Field(
        None,
        description="Brief location description (e.g., 'San Francisco, CA')",
    )

    rating: Optional[float] = Field(
        None,
        description="Average user rating",
        ge=0.0,
        le=5.0,
    )

    price_range: Optional[str] = Field(
        None,
        description="Textual price indicator",
    )

    data_source: DataSource = Field(
        ...,
        description="Origin of information",
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "hotel_id": "marriott-downtown-sf-001",
                "name": "Marriott Downtown San Francisco",
                "location_summary": "San Francisco, CA",
                "rating": 4.2,
                "price_range": "$$$ (200-350 USD/night)",
                "data_source": "SKYSCANNER",
            }
        }
