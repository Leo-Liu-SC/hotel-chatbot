"""
Hotel Information Chatbot - Conversation Data Model
Feature: 001-hotel-chatbot

Represents an ongoing dialogue session between user and chatbot.
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, field_validator


class MessageRole(str, Enum):
    """
    Role of the message sender.
    """

    USER = "user"
    """Message from the user"""

    ASSISTANT = "assistant"
    """Message from the chatbot assistant"""


class SessionStatus(str, Enum):
    """
    Current status of the conversation session.

    State Transitions:
        ACTIVE → IDLE (after 5 min inactivity)
        IDLE → ACTIVE (on new message)
        IDLE → EXPIRED (after TTL reached)
        ACTIVE → EXPIRED (after TTL reached)
        ACTIVE → ERROR (on system failure)
        ERROR → ACTIVE (on recovery/new session)
    """

    ACTIVE = "ACTIVE"
    """Conversation in progress"""

    IDLE = "IDLE"
    """No activity for >5 minutes"""

    EXPIRED = "EXPIRED"
    """TTL reached, session closed"""

    ERROR = "ERROR"
    """Unrecoverable error occurred"""


class Message(BaseModel):
    """
    Represents a single message in the conversation history.

    Attributes:
        role: Who sent the message (user or assistant)
        content: Message content
        timestamp: When message was sent
    """

    role: MessageRole = Field(
        ...,
        description="Who sent the message",
    )

    content: str = Field(
        ...,
        description="Message content",
        min_length=1,
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When message was sent",
    )

    @field_validator("content")
    @classmethod
    def validate_content_not_empty(cls, v: str) -> str:
        """Validate that content is not empty after stripping."""
        if not v.strip():
            raise ValueError("Message content cannot be empty")
        return v.strip()

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "role": "user",
                "content": "Tell me about Marriott Downtown",
                "timestamp": "2025-11-29T10:15:30Z",
            }
        }


class ConversationContext(BaseModel):
    """
    Current conversation state and context.

    Tracks recently discussed hotels, active comparisons, and pending
    clarifications to enable contextual follow-up queries.

    Attributes:
        last_mentioned_hotels: Hotels discussed recently
        active_comparison: Hotels being compared (if any)
        pending_clarification: Clarification question awaiting answer
    """

    last_mentioned_hotels: List[str] = Field(
        default_factory=list,
        description="Hotels discussed recently",
    )

    active_comparison: Optional[List[str]] = Field(
        None,
        description="Hotels being compared (if any)",
    )

    pending_clarification: Optional[str] = Field(
        None,
        description="Clarification question awaiting answer",
    )

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "last_mentioned_hotels": ["Marriott Downtown San Francisco"],
                "active_comparison": None,
                "pending_clarification": None,
            }
        }


class Conversation(BaseModel):
    """
    Represents an ongoing dialogue session between user and chatbot.

    This model maintains conversation state, message history, and context
    to enable natural follow-up queries and multi-turn conversations.

    Attributes:
        session_id: Unique session identifier
        created_at: Session start timestamp
        last_activity_at: Last message timestamp
        message_history: Ordered list of messages
        current_context: Current conversation state
        exchange_count: Number of user-assistant exchanges
        status: Session status

    Business Rules:
        - Maximum 20 exchanges per session
        - Session expires after 60 minutes of inactivity
        - Maximum 40 messages (20 exchanges) in history

    Example:
        >>> conversation = Conversation(
        ...     session_id=UUID("a1b2c3d4-e5f6-7890-abcd-ef1234567890"),
        ...     message_history=[
        ...         Message(role=MessageRole.USER, content="Tell me about Marriott"),
        ...         Message(role=MessageRole.ASSISTANT, content="Marriott Downtown..."),
        ...     ],
        ...     exchange_count=1,
        ...     status=SessionStatus.ACTIVE
        ... )
    """

    session_id: UUID = Field(
        default_factory=uuid4,
        description="Unique session identifier",
    )

    created_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Session start timestamp",
    )

    last_activity_at: datetime = Field(
        default_factory=datetime.utcnow,
        description="Last message timestamp",
    )

    message_history: List[Message] = Field(
        default_factory=list,
        description="Ordered list of messages",
    )

    current_context: ConversationContext = Field(
        default_factory=ConversationContext,
        description="Current conversation state",
    )

    exchange_count: int = Field(
        default=0,
        description="Number of user-assistant exchanges",
        ge=0,
        le=20,
    )

    status: SessionStatus = Field(
        default=SessionStatus.ACTIVE,
        description="Session status",
    )

    @field_validator("message_history")
    @classmethod
    def validate_message_history(cls, v: List[Message]) -> List[Message]:
        """
        Validate message history length.

        Args:
            v: List of messages

        Returns:
            List[Message]: Validated message history

        Raises:
            ValueError: If message history exceeds 40 messages
        """
        if len(v) > 40:
            raise ValueError("Message history cannot exceed 40 messages (20 exchanges)")
        return v

    @field_validator("last_activity_at")
    @classmethod
    def validate_last_activity(cls, v: datetime, info) -> datetime:
        """
        Validate that last activity is not before session creation.

        Args:
            v: Last activity timestamp
            info: Validation info containing other field values

        Returns:
            datetime: Validated last activity timestamp

        Raises:
            ValueError: If last activity is before created_at
        """
        created_at = info.data.get("created_at")
        if created_at and v < created_at:
            raise ValueError("last_activity_at must be >= created_at")
        return v

    def add_message(self, role: MessageRole, content: str) -> None:
        """
        Add a message to the conversation history.

        Updates last_activity_at and increments exchange_count if
        this is a user message.

        Args:
            role: Who is sending the message
            content: Message content

        Raises:
            ValueError: If adding message would exceed limits
        """
        if len(self.message_history) >= 40:
            raise ValueError("Cannot add message: history limit reached")

        message = Message(
            role=role,
            content=content,
            timestamp=datetime.utcnow(),
        )

        self.message_history.append(message)
        self.last_activity_at = message.timestamp

        # Increment exchange count when user sends a message
        if role == MessageRole.USER:
            if self.exchange_count >= 20:
                raise ValueError("Cannot add message: exchange limit reached")
            self.exchange_count += 1

    def update_context(
        self,
        last_mentioned_hotels: Optional[List[str]] = None,
        active_comparison: Optional[List[str]] = None,
        pending_clarification: Optional[str] = None,
    ) -> None:
        """
        Update conversation context.

        Args:
            last_mentioned_hotels: Hotels to set as recently discussed
            active_comparison: Hotels currently being compared
            pending_clarification: Clarification question awaiting answer
        """
        if last_mentioned_hotels is not None:
            self.current_context.last_mentioned_hotels = last_mentioned_hotels

        if active_comparison is not None:
            self.current_context.active_comparison = active_comparison

        if pending_clarification is not None:
            self.current_context.pending_clarification = pending_clarification

    def is_exchange_limit_reached(self) -> bool:
        """
        Check if conversation has reached maximum exchanges.

        Returns:
            bool: True if limit reached, False otherwise
        """
        return self.exchange_count >= 20

    def should_warn_about_limit(self) -> bool:
        """
        Check if user should be warned about approaching limit.

        Returns:
            bool: True if user should be warned (at 18+ exchanges)
        """
        return self.exchange_count >= 18

    class Config:
        """Pydantic model configuration."""

        json_schema_extra = {
            "example": {
                "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "created_at": "2025-11-29T10:00:00Z",
                "last_activity_at": "2025-11-29T10:15:45Z",
                "message_history": [
                    {
                        "role": "user",
                        "content": "Tell me about Marriott Downtown",
                        "timestamp": "2025-11-29T10:15:30Z",
                    },
                    {
                        "role": "assistant",
                        "content": "Marriott Downtown San Francisco is located at...",
                        "timestamp": "2025-11-29T10:15:35Z",
                    },
                ],
                "current_context": {
                    "last_mentioned_hotels": ["Marriott Downtown San Francisco"],
                    "active_comparison": None,
                    "pending_clarification": None,
                },
                "exchange_count": 1,
                "status": "ACTIVE",
            }
        }
