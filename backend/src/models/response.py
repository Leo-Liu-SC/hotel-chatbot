"""
Hotel Information Chatbot - Response Data Model
Feature: 001-hotel-chatbot

Represents the chatbot's answer to a user query.
"""

from datetime import datetime
from enum import Enum
from typing import List
from uuid import UUID
from pydantic import BaseModel, Field, field_validator


class SourceType(str, Enum):
    """
    Type of data source used to generate response.
    """

    SKYSCANNER = "SKYSCANNER"
    """Data from Skyscanner.net (primary source)"""

    GOOGLE_SEARCH = "GOOGLE_SEARCH"
    """Data from Google Custom Search API (fallback)"""

    CACHED = "CACHED"
    """Data from Redis cache"""


class DataSourceEntry(BaseModel):
    """
    Information about a data source used in the response.

    Tracks where hotel information came from and the reliability
    of that source.

    Attributes:
        source_type: Type of data source
        hotel_name: Hotel this source applies to
        retrieved_at: When data was fetched
        reliability_score: Confidence in this source (0.0-1.0)
    """

    source_type: SourceType = Field(
        ...,
        description="Type of data source",
    )

    hotel_name: str = Field(
        ...,
        description="Hotel this source applies to",
        min_length=1,
    )

    retrieved_at: datetime = Field(
        ...,
        description="When data was fetched",
    )

    reliability_score: float = Field(
        ...,
        description="Confidence in this source",
        ge=0.0,
        le=1.0,
    )

    @field_validator("hotel_name")
    @classmethod
    def validate_hotel_name_not_empty(cls, v: str) -> str:
        """Validate that hotel name is not empty after stripping."""
        if not v.strip():
            raise ValueError("Hotel name cannot be empty")
        return v.strip()

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "source_type": "SKYSCANNER",
                "hotel_name": "Marriott Downtown San Francisco",
                "retrieved_at": "2025-11-29T10:15:35Z",
                "reliability_score": 0.95,
            }
        }


class Response(BaseModel):
    """
    Represents the chatbot's answer to a user query.

    This model captures the generated response along with metadata about
    the hotels included, data sources used, and response generation metrics.

    Attributes:
        response_id: Unique identifier
        query_id: Reference to original query
        session_id: Reference to conversation session
        content: Formatted response text (may include markdown)
        hotels_included: List of hotel IDs referenced in response
        data_sources: Sources used to generate response
        confidence_score: Confidence in response accuracy (0.0-1.0)
        generated_at: Response generation timestamp
        response_time_ms: Time taken to generate (milliseconds)

    Business Rules:
        - content must not be empty
        - Must include at least one data source if hotels are referenced
        - response_time_ms must be > 0

    Example:
        >>> response = Response(
        ...     response_id="resp-001",
        ...     query_id=UUID("550e8400-e29b-41d4-a716-446655440000"),
        ...     session_id=UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890"),
        ...     content="**Marriott Downtown San Francisco** (⭐ 4.2/5.0)...",
        ...     hotels_included=["marriott-downtown-sf-001"],
        ...     data_sources=[...],
        ...     confidence_score=0.92,
        ...     response_time_ms=4250
        ... )
    """

    response_id: str = Field(
        ...,
        description="Unique identifier",
    )

    query_id: UUID = Field(
        ...,
        description="Reference to original query",
    )

    session_id: UUID = Field(
        ...,
        description="Reference to conversation session",
    )

    content: str = Field(
        ...,
        description="Formatted response text (may include markdown)",
        min_length=1,
    )

    hotels_included: List[str] = Field(
        default_factory=list,
        description="List of hotel IDs referenced in response",
    )

    data_sources: List[DataSourceEntry] = Field(
        default_factory=list,
        description="Sources used to generate response",
    )

    confidence_score: float = Field(
        ...,
        description="Confidence in response accuracy",
        ge=0.0,
        le=1.0,
    )

    generated_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Response generation timestamp",
    )

    response_time_ms: int = Field(
        ...,
        description="Time taken to generate (milliseconds)",
        ge=0,
    )

    @field_validator("content")
    @classmethod
    def validate_content_not_empty(cls, v: str) -> str:
        """
        Validate that content is not empty after stripping.

        Args:
            v: Content value to validate

        Returns:
            str: Validated content

        Raises:
            ValueError: If content is empty after stripping
        """
        if not v.strip():
            raise ValueError("Response content cannot be empty")
        return v.strip()

    @field_validator("data_sources")
    @classmethod
    def validate_data_sources(cls, v: List[DataSourceEntry], info) -> List[DataSourceEntry]:
        """
        Validate that data sources are provided if hotels are referenced.

        Args:
            v: List of data sources
            info: Validation info containing other field values

        Returns:
            List[DataSourceEntry]: Validated data sources

        Raises:
            ValueError: If hotels are referenced but no sources provided
        """
        hotels_included = info.data.get("hotels_included", [])
        if hotels_included and not v:
            raise ValueError(
                "Must include at least one data source when hotels are referenced"
            )
        return v

    def get_source_summary(self) -> str:
        """
        Generate a human-readable summary of data sources.

        Returns:
            str: Source summary (e.g., "Skyscanner (2 hotels), Google Search (1 hotel)")
        """
        if not self.data_sources:
            return "No external sources"

        source_counts = {}
        for source in self.data_sources:
            source_type = source.source_type.value
            source_counts[source_type] = source_counts.get(source_type, 0) + 1

        parts = []
        for source_type, count in source_counts.items():
            hotel_text = "hotel" if count == 1 else "hotels"
            parts.append(f"{source_type.title()} ({count} {hotel_text})")

        return ", ".join(parts)

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "response_id": "resp-001",
                "query_id": "550e8400-e29b-41d4-a716-446655440000",
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "content": "**Marriott Downtown San Francisco** (⭐ 4.2/5.0)\n\n📍 55 Fourth Street, San Francisco, CA\n\n🏨 **Amenities**: WiFi, Pool, Gym, Restaurant, Room Service\n\n💵 **Price Range**: $$$ (200-350 USD/night)\n\n_Source: Skyscanner (retrieved 2 minutes ago)_",
                "hotels_included": ["marriott-downtown-sf-001"],
                "data_sources": [
                    {
                        "source_type": "SKYSCANNER",
                        "hotel_name": "Marriott Downtown San Francisco",
                        "retrieved_at": "2025-11-29T10:15:35Z",
                        "reliability_score": 0.95,
                    }
                ],
                "confidence_score": 0.92,
                "generated_at": "2025-11-29T10:15:45Z",
                "response_time_ms": 4250,
            }
        }


class ChatMessageResponse(BaseModel):
    """
    API response model for chat messages.

    Simplified version of Response for API communication.
    """

    response: str = Field(
        ...,
        description="Chatbot's formatted response",
    )

    session_id: str = Field(
        ...,
        description="Session ID for follow-ups",
    )

    hotels: List[str] = Field(
        default_factory=list,
        description="Hotel names referenced in response",
    )

    sources: List[str] = Field(
        default_factory=list,
        description="Data sources used (e.g., 'Skyscanner', 'Google Search')",
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "response": "**Marriott Downtown San Francisco** is a highly-rated hotel...",
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "hotels": ["Marriott Downtown San Francisco"],
                "sources": ["Skyscanner"],
            }
        }
