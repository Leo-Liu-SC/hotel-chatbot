"""
Hotel Information Chatbot - Error Response Models
Feature: 001-hotel-chatbot

Provides consistent error response models and exception classes
for standardized error handling across the API.
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field


class ErrorCode(str, Enum):
    """
    Machine-readable error codes for API errors.

    These codes allow clients to programmatically handle different error types.
    """

    INVALID_INPUT = "INVALID_INPUT"
    MESSAGE_TOO_LONG = "MESSAGE_TOO_LONG"
    RATE_LIMIT_EXCEEDED = "RATE_LIMIT_EXCEEDED"
    SESSION_NOT_FOUND = "SESSION_NOT_FOUND"
    HOTEL_NOT_FOUND = "HOTEL_NOT_FOUND"
    INVALID_COMPARISON_COUNT = "INVALID_COMPARISON_COUNT"
    INTERNAL_ERROR = "INTERNAL_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"


class ErrorResponse(BaseModel):
    """
    Standardized error response model for all API errors.

    All error responses follow this consistent structure to enable
    uniform error handling on the client side.

    Example:
        {
            "error": "Message exceeds maximum length of 500 characters",
            "error_code": "MESSAGE_TOO_LONG",
            "details": "Received 523 characters",
            "retry_after": null
        }
    """

    error: str = Field(
        ...,
        description="Human-readable error message explaining what went wrong",
        min_length=1,
    )

    error_code: ErrorCode = Field(
        ...,
        description="Machine-readable error code for programmatic handling",
    )

    details: Optional[str] = Field(
        None,
        description="Additional context about the error (optional)",
    )

    retry_after: Optional[int] = Field(
        None,
        description="Seconds to wait before retrying (for rate limit errors)",
        ge=0,
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "error": "Rate limit exceeded",
                "error_code": "RATE_LIMIT_EXCEEDED",
                "details": "Maximum 10 requests per minute allowed",
                "retry_after": 45,
            }
        }


class ChatbotException(Exception):
    """
    Base exception class for chatbot-specific errors.

    All custom exceptions inherit from this class to enable
    consistent exception handling and error response generation.

    Attributes:
        message: Human-readable error message
        error_code: Machine-readable error code
        details: Optional additional context
        status_code: HTTP status code for the error response
    """

    def __init__(
        self,
        message: str,
        error_code: ErrorCode,
        details: Optional[str] = None,
        status_code: int = 400,
    ) -> None:
        """
        Initialize chatbot exception.

        Args:
            message: Human-readable error message
            error_code: Machine-readable error code
            details: Optional additional context
            status_code: HTTP status code (default: 400)
        """
        self.message = message
        self.error_code = error_code
        self.details = details
        self.status_code = status_code
        super().__init__(message)

    def to_error_response(self) -> ErrorResponse:
        """
        Convert exception to ErrorResponse model.

        Returns:
            ErrorResponse: Standardized error response
        """
        return ErrorResponse(
            error=self.message,
            error_code=self.error_code,
            details=self.details,
        )


class InvalidInputException(ChatbotException):
    """Exception raised for invalid user input."""

    def __init__(self, message: str, details: Optional[str] = None) -> None:
        """
        Initialize invalid input exception.

        Args:
            message: Human-readable error message
            details: Optional additional context
        """
        super().__init__(
            message=message,
            error_code=ErrorCode.INVALID_INPUT,
            details=details,
            status_code=400,
        )


class MessageTooLongException(ChatbotException):
    """Exception raised when message exceeds maximum length."""

    def __init__(self, max_length: int, actual_length: int) -> None:
        """
        Initialize message too long exception.

        Args:
            max_length: Maximum allowed length
            actual_length: Actual message length
        """
        super().__init__(
            message=f"Message exceeds maximum length of {max_length} characters",
            error_code=ErrorCode.MESSAGE_TOO_LONG,
            details=f"Received {actual_length} characters",
            status_code=400,
        )


class RateLimitException(ChatbotException):
    """Exception raised when rate limit is exceeded."""

    def __init__(self, retry_after: int, limit_description: str) -> None:
        """
        Initialize rate limit exception.

        Args:
            retry_after: Seconds to wait before retrying
            limit_description: Description of the rate limit
        """
        self.retry_after = retry_after
        super().__init__(
            message="Rate limit exceeded",
            error_code=ErrorCode.RATE_LIMIT_EXCEEDED,
            details=limit_description,
            status_code=429,
        )

    def to_error_response(self) -> ErrorResponse:
        """
        Convert exception to ErrorResponse with retry_after.

        Returns:
            ErrorResponse: Error response with retry_after field
        """
        return ErrorResponse(
            error=self.message,
            error_code=self.error_code,
            details=self.details,
            retry_after=self.retry_after,
        )


class SessionNotFoundException(ChatbotException):
    """Exception raised when session is not found."""

    def __init__(self, session_id: str) -> None:
        """
        Initialize session not found exception.

        Args:
            session_id: Session ID that was not found
        """
        super().__init__(
            message="Session not found or expired",
            error_code=ErrorCode.SESSION_NOT_FOUND,
            details=f"Session ID: {session_id}",
            status_code=404,
        )


class HotelNotFoundException(ChatbotException):
    """Exception raised when hotel is not found."""

    def __init__(self, hotel_name: str) -> None:
        """
        Initialize hotel not found exception.

        Args:
            hotel_name: Name of hotel that was not found
        """
        super().__init__(
            message=f"Hotel '{hotel_name}' not found",
            error_code=ErrorCode.HOTEL_NOT_FOUND,
            details="Unable to retrieve information from Skyscanner or internet search",
            status_code=404,
        )


class InvalidComparisonCountException(ChatbotException):
    """Exception raised when comparison request exceeds maximum hotels."""

    def __init__(self, max_hotels: int, requested_hotels: int) -> None:
        """
        Initialize invalid comparison count exception.

        Args:
            max_hotels: Maximum number of hotels allowed
            requested_hotels: Number of hotels requested
        """
        super().__init__(
            message=f"Cannot compare more than {max_hotels} hotels at once",
            error_code=ErrorCode.INVALID_COMPARISON_COUNT,
            details=f"Requested: {requested_hotels} hotels. Please narrow down your selection.",
            status_code=400,
        )


class InternalServerException(ChatbotException):
    """Exception raised for internal server errors."""

    def __init__(self, details: Optional[str] = None) -> None:
        """
        Initialize internal server exception.

        Args:
            details: Optional additional context
        """
        super().__init__(
            message="An internal error occurred",
            error_code=ErrorCode.INTERNAL_ERROR,
            details=details,
            status_code=500,
        )


class ServiceUnavailableException(ChatbotException):
    """Exception raised when external service is unavailable."""

    def __init__(self, service_name: str, details: Optional[str] = None) -> None:
        """
        Initialize service unavailable exception.

        Args:
            service_name: Name of unavailable service
            details: Optional additional context
        """
        super().__init__(
            message=f"{service_name} is currently unavailable",
            error_code=ErrorCode.SERVICE_UNAVAILABLE,
            details=details,
            status_code=503,
        )
