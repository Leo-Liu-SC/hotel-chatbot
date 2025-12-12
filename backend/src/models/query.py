"""
Hotel Information Chatbot - Query Data Model
Feature: 001-hotel-chatbot

Represents a user's natural language question about hotels.
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, field_validator


class IntentType(str, Enum):
    """
    Classification of query purpose.

    Determines how the chatbot will process and respond to the query.
    """

    SINGLE_HOTEL_INFO = "SINGLE_HOTEL_INFO"
    """User asking about one specific hotel"""

    HOTEL_COMPARISON = "HOTEL_COMPARISON"
    """User comparing multiple hotels"""

    FOLLOW_UP = "FOLLOW_UP"
    """Continuation of previous query (uses context)"""

    CLARIFICATION_NEEDED = "CLARIFICATION_NEEDED"
    """Ambiguous query requiring user clarification"""

    UNKNOWN = "UNKNOWN"
    """Could not determine intent"""


class Query(BaseModel):
    """
    Represents a user's natural language question about hotels.

    This model captures the raw user input along with extracted intent
    and entities identified through NLP processing.

    Attributes:
        query_id: Unique identifier for this query
        session_id: Reference to conversation session
        text: Raw user input string
        timestamp: When query was received
        extracted_hotels: List of hotel names identified in the query
        intent_type: Classification of query purpose
        confidence_score: Confidence in intent classification (0.0-1.0)

    Example:
        >>> query = Query(
        ...     session_id=UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890"),
        ...     text="Compare Marriott Downtown and Hilton Garden Inn",
        ...     extracted_hotels=["Marriott Downtown", "Hilton Garden Inn"],
        ...     intent_type=IntentType.HOTEL_COMPARISON,
        ...     confidence_score=0.92
        ... )
    """

    query_id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier for this query",
    )

    session_id: UUID = Field(
        ...,
        description="Reference to conversation session",
    )

    text: str = Field(
        ...,
        description="Raw user input string",
        min_length=1,
        max_length=500,
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When query was received",
    )

    extracted_hotels: List[str] = Field(
        default_factory=list,
        description="List of hotel names identified in the query (may be empty for follow-up queries)",
    )

    intent_type: IntentType = Field(
        ...,
        description="Classification of query purpose",
    )

    confidence_score: float = Field(
        ...,
        description="Confidence in intent classification",
        ge=0.0,
        le=1.0,
    )

    @field_validator("text")
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        """
        Validate that text is not empty after stripping whitespace.

        Args:
            v: Text value to validate

        Returns:
            str: Validated text

        Raises:
            ValueError: If text is empty after stripping
        """
        if not v.strip():
            raise ValueError("Query text cannot be empty")
        return v.strip()

    @field_validator("extracted_hotels")
    @classmethod
    def validate_extracted_hotels(cls, v: List[str]) -> List[str]:
        """
        Validate and clean extracted hotel names.

        Args:
            v: List of hotel names

        Returns:
            List[str]: Cleaned list of hotel names

        Raises:
            ValueError: If any hotel name is empty
        """
        cleaned = []
        for hotel_name in v:
            if not hotel_name.strip():
                raise ValueError("Hotel names cannot be empty")
            cleaned.append(hotel_name.strip())
        return cleaned

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "query_id": "550e8400-e29b-41d4-a716-446655440000",
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "text": "Compare Marriott Downtown and Hilton Garden Inn",
                "timestamp": "2025-11-29T10:15:30Z",
                "extracted_hotels": ["Marriott Downtown", "Hilton Garden Inn"],
                "intent_type": "HOTEL_COMPARISON",
                "confidence_score": 0.92,
            }
        }


class QueryCreate(BaseModel):
    """
    Model for creating a new query (API request).

    Used when receiving user input via API.
    """

    session_id: Optional[UUID] = Field(
        None,
        description="Optional existing session ID",
    )

    text: str = Field(
        ...,
        description="User's message",
        min_length=1,
        max_length=500,
    )

    @field_validator("text")
    @classmethod
    def validate_text_not_empty(cls, v: str) -> str:
        """Validate that text is not empty after stripping."""
        if not v.strip():
            raise ValueError("Query text cannot be empty")
        return v.strip()

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "text": "Tell me about the Marriott Downtown",
            }
        }
