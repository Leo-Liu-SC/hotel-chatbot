"""
Hotel Information Chatbot - Chat API Routes
Feature: 001-hotel-chatbot

Implements POST /api/chat/message endpoint for conversational chatbot interactions.
Follows OpenAPI specification defined in contracts/chatbot-api.yaml.
"""

from fastapi import APIRouter, HTTPException, status, Depends, Request
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field

from src.models.response import ChatMessageResponse
from src.models.conversation import Conversation
from src.models.error import (
    ErrorResponse,
    InvalidInputException,
    MessageTooLongException,
    InternalServerException,
    SessionNotFoundException,
)
from src.services.conversation_service import ConversationService
from src.api.middleware.rate_limit import get_limiter, default_rate_limit
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# Create router for chat endpoints
router = APIRouter(prefix="/api/chat", tags=["chat"])

# Get rate limiter
limiter = get_limiter()


# API Request Model
class ChatMessageRequest(BaseModel):
    """
    Request model for chat message endpoint.

    Matches OpenAPI specification for POST /api/chat/message.
    """

    message: str = Field(
        ...,
        description="User's message text",
        min_length=1,
        max_length=500,
    )

    session_id: Optional[str] = Field(
        None,
        description="Optional existing session ID (UUID format)",
    )


# Conversation service singleton
_conversation_service: Optional[ConversationService] = None


def get_conversation_service() -> ConversationService:
    """
    Get or create conversation service instance.

    Returns:
        ConversationService: Singleton conversation service
    """
    global _conversation_service

    if _conversation_service is None:
        _conversation_service = ConversationService()
        logger.info("ConversationService initialized for API routes")

    return _conversation_service


@router.post(
    "/message",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Send a chat message",
    description="Send a natural language message to the chatbot and receive a response with hotel information.",
    responses={
        200: {
            "description": "Successful response with chatbot answer",
            "model": ChatMessageResponse,
        },
        400: {
            "description": "Bad request - invalid input",
            "model": ErrorResponse,
        },
        429: {
            "description": "Too many requests - rate limit exceeded",
            "model": ErrorResponse,
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse,
        },
    },
)
@limiter.limit(default_rate_limit())
async def send_chat_message(
    request: Request,
    body: ChatMessageRequest,
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> ChatMessageResponse:
    """
    Send a chat message and receive a response.

    Processes user's natural language query about hotels and returns
    formatted response with hotel information and source attribution.

    Args:
        request: FastAPI Request object (required for rate limiter)
        body: Chat message request with message and optional session_id
        conversation_service: Injected conversation service

    Returns:
        ChatMessageResponse: Chatbot response with hotels and sources

    Raises:
        HTTPException: For validation errors or internal errors

    Example:
        POST /api/chat/message
        {
            "message": "Tell me about the Marriott Downtown",
            "session_id": null
        }

        Response:
        {
            "response": "**Marriott Downtown** (⭐ 4.2/5.0)...",
            "session_id": "a1b2c3d4-...",
            "hotels": ["Marriott Downtown"],
            "sources": ["Skyscanner"]
        }
    """
    try:
        # Validate message length (Pydantic already validates, but double-check)
        if len(body.message) > 500:
            logger.warning(
                f"Message too long: {len(body.message)} characters",
                extra={"message_length": len(body.message)},
            )
            raise MessageTooLongException(max_length=500, actual_length=len(body.message))

        # Validate message not empty (already done by Pydantic, but double-check)
        if not body.message.strip():
            logger.warning("Empty message received")
            raise InvalidInputException(
                message="Message cannot be empty",
                details="The 'message' field is required and must not be empty",
            )

        # Parse session_id from string to UUID if provided
        session_uuid = None
        if body.session_id:
            try:
                session_uuid = UUID(body.session_id)
            except ValueError:
                logger.warning(f"Invalid session_id format: {body.session_id}")
                raise InvalidInputException(
                    message="Invalid session_id format",
                    details="session_id must be a valid UUID",
                )

        logger.info(
            f"Received chat message: '{body.message[:50]}...'",
            extra={
                "message_length": len(body.message),
                "has_session": session_uuid is not None,
            },
        )

        # Process message through conversation service
        response = await conversation_service.process_message(
            message=body.message, session_id=session_uuid
        )

        # Extract hotel names from response
        hotel_names = []
        if response.data_sources:
            hotel_names = [source.hotel_name for source in response.data_sources]

        # Extract source names
        source_names = []
        if response.data_sources:
            seen_sources = set()
            for source in response.data_sources:
                source_name = source.source_type.value.replace("_", " ").title()
                if source_name not in seen_sources:
                    source_names.append(source_name)
                    seen_sources.add(source_name)

        # Build API response
        api_response = ChatMessageResponse(
            response=response.content,
            session_id=str(response.session_id),
            hotels=hotel_names,
            sources=source_names,
        )

        logger.info(
            "Chat response generated successfully",
            extra={
                "session_id": str(response.session_id),
                "hotel_count": len(hotel_names),
                "response_time_ms": response.response_time_ms,
            },
        )

        return api_response

    except (InvalidInputException, MessageTooLongException) as e:
        # Validation errors - return 400
        logger.warning(f"Validation error: {e.message}", extra={"error_code": e.error_code.value})
        raise HTTPException(
            status_code=e.status_code,
            detail=e.to_error_response().model_dump(),
        )

    except ValueError as e:
        # ValueError from conversation service - treat as invalid input
        logger.warning(f"Value error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=InvalidInputException(
                message=str(e), details="Invalid input provided"
            )
            .to_error_response()
            .model_dump(),
        )

    except Exception as e:
        # Unexpected error - return 500
        logger.error(f"Unexpected error processing chat message: {e}", exc_info=True)

        error = InternalServerException(details=str(e) if logger.level == "DEBUG" else None)

        raise HTTPException(
            status_code=error.status_code,
            detail=error.to_error_response().model_dump(),
        )


@router.get(
    "/session/{session_id}",
    response_model=Conversation,
    status_code=status.HTTP_200_OK,
    summary="Get session information",
    description="Retrieve conversation history and context for a given session ID.",
    responses={
        200: {
            "description": "Session information retrieved successfully",
            "model": Conversation,
        },
        404: {
            "description": "Session not found or expired",
            "model": ErrorResponse,
        },
        400: {
            "description": "Invalid session ID format",
            "model": ErrorResponse,
        },
        500: {
            "description": "Internal server error",
            "model": ErrorResponse,
        },
    },
)
async def get_session(
    session_id: str,
    conversation_service: ConversationService = Depends(get_conversation_service),
) -> Conversation:
    """
    Get session information including conversation history and context.

    Retrieves complete conversation state including:
    - Message history (user and assistant messages)
    - Current context (last_mentioned_hotels, etc.)
    - Session metadata (created_at, exchange_count, status)

    Args:
        session_id: Session UUID as string
        conversation_service: Injected conversation service

    Returns:
        Conversation: Complete conversation object

    Raises:
        HTTPException: For invalid session ID or session not found

    Example:
        GET /api/chat/session/a1b2c3d4-e5f6-7890-abcd-ef1234567890

        Response:
        {
            "session_id": "a1b2c3d4-...",
            "created_at": "2025-11-30T10:00:00Z",
            "message_history": [...],
            "current_context": {
                "last_mentioned_hotels": ["Marriott Downtown"]
            },
            "exchange_count": 2,
            "status": "ACTIVE"
        }
    """
    try:
        # Validate and parse session_id
        try:
            session_uuid = UUID(session_id)
        except ValueError:
            logger.warning(f"Invalid session_id format: {session_id}")
            raise InvalidInputException(
                message="Invalid session_id format",
                details="session_id must be a valid UUID",
            )

        logger.info(
            f"Retrieving session: {session_id}",
            extra={"session_id": session_id},
        )

        # Ensure session repository is initialized
        session_repo = await conversation_service._ensure_session_repository()

        # Retrieve session
        conversation = await session_repo.get_session(session_uuid)

        if not conversation:
            logger.info(f"Session not found: {session_id}")
            raise SessionNotFoundException(session_id=session_id)

        logger.info(
            f"Session retrieved successfully: {session_id}",
            extra={
                "session_id": session_id,
                "exchange_count": conversation.exchange_count,
                "status": conversation.status.value,
            },
        )

        return conversation

    except (InvalidInputException, SessionNotFoundException) as e:
        # Known errors - return appropriate status code
        logger.warning(
            f"Session retrieval error: {e.message}",
            extra={"error_code": e.error_code.value},
        )
        raise HTTPException(
            status_code=e.status_code,
            detail=e.to_error_response().model_dump(),
        )

    except Exception as e:
        # Unexpected error - return 500
        logger.error(f"Unexpected error retrieving session: {e}", exc_info=True)

        error = InternalServerException(
            details=str(e) if logger.level == "DEBUG" else None
        )

        raise HTTPException(
            status_code=error.status_code,
            detail=error.to_error_response().model_dump(),
        )
