"""
Hotel Information Chatbot - Session Repository
Feature: 001-hotel-chatbot

Manages conversation sessions in Redis with automatic expiry.
"""

import json
import os
from typing import Optional
from uuid import UUID

from src.models.conversation import Conversation, SessionStatus
from src.repositories.redis_client import RedisClient
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class SessionRepository:
    """
    Repository for managing conversation sessions in Redis.

    Sessions are stored with a 1-hour TTL and automatically expire.
    Key pattern: session:{session_id}

    Attributes:
        redis_client: Redis client instance
        session_ttl: Time-to-live for sessions in seconds (default: 3600)
    """

    def __init__(self, redis_client: RedisClient) -> None:
        """
        Initialize session repository.

        Args:
            redis_client: Connected Redis client instance
        """
        self.redis_client = redis_client
        self.session_ttl = int(os.getenv("SESSION_TTL", "3600"))

    def _get_key(self, session_id: UUID) -> str:
        """
        Generate Redis key for session.

        Args:
            session_id: Session UUID

        Returns:
            str: Redis key
        """
        return f"session:{str(session_id)}"

    async def create_session(self, conversation: Conversation) -> bool:
        """
        Create a new session in Redis.

        Args:
            conversation: Conversation object to store

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            key = self._get_key(conversation.session_id)
            value = conversation.model_dump_json()

            success = await self.redis_client.set_with_ttl(
                key, value, self.session_ttl
            )

            if success:
                logger.info(
                    f"Created session {conversation.session_id}",
                    extra={"session_id": str(conversation.session_id)},
                )
            else:
                logger.error(f"Failed to create session {conversation.session_id}")

            return success

        except Exception as e:
            logger.error(
                f"Error creating session {conversation.session_id}: {e}",
                exc_info=True,
            )
            return False

    async def get_session(self, session_id: UUID) -> Optional[Conversation]:
        """
        Retrieve a session from Redis.

        Args:
            session_id: Session UUID to retrieve

        Returns:
            Optional[Conversation]: Conversation object if found, None otherwise
        """
        try:
            key = self._get_key(session_id)
            value = await self.redis_client.get(key)

            if not value:
                logger.debug(f"Session {session_id} not found")
                return None

            # Deserialize JSON to Conversation object
            conversation_dict = json.loads(value)
            conversation = Conversation(**conversation_dict)

            logger.debug(
                f"Retrieved session {session_id}",
                extra={"session_id": str(session_id)},
            )

            return conversation

        except json.JSONDecodeError as e:
            logger.error(
                f"Error deserializing session {session_id}: {e}",
                exc_info=True,
            )
            return None
        except Exception as e:
            logger.error(
                f"Error retrieving session {session_id}: {e}",
                exc_info=True,
            )
            return None

    async def update_session(self, conversation: Conversation) -> bool:
        """
        Update an existing session in Redis.

        Resets the TTL to the configured value.

        Args:
            conversation: Updated conversation object

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            key = self._get_key(conversation.session_id)
            value = conversation.model_dump_json()

            # Check if session exists
            exists = await self.redis_client.exists(key)
            if not exists:
                logger.warning(
                    f"Attempted to update non-existent session {conversation.session_id}"
                )
                return False

            # Update with fresh TTL
            success = await self.redis_client.set_with_ttl(
                key, value, self.session_ttl
            )

            if success:
                logger.debug(
                    f"Updated session {conversation.session_id}",
                    extra={"session_id": str(conversation.session_id)},
                )
            else:
                logger.error(f"Failed to update session {conversation.session_id}")

            return success

        except Exception as e:
            logger.error(
                f"Error updating session {conversation.session_id}: {e}",
                exc_info=True,
            )
            return False

    async def delete_session(self, session_id: UUID) -> bool:
        """
        Delete a session from Redis.

        Args:
            session_id: Session UUID to delete

        Returns:
            bool: True if session was deleted, False otherwise
        """
        try:
            key = self._get_key(session_id)
            success = await self.redis_client.delete(key)

            if success:
                logger.info(
                    f"Deleted session {session_id}",
                    extra={"session_id": str(session_id)},
                )
            else:
                logger.warning(
                    f"Session {session_id} not found for deletion",
                    extra={"session_id": str(session_id)},
                )

            return success

        except Exception as e:
            logger.error(
                f"Error deleting session {session_id}: {e}",
                exc_info=True,
            )
            return False

    async def session_exists(self, session_id: UUID) -> bool:
        """
        Check if a session exists in Redis.

        Args:
            session_id: Session UUID to check

        Returns:
            bool: True if session exists, False otherwise
        """
        try:
            key = self._get_key(session_id)
            exists = await self.redis_client.exists(key)

            logger.debug(
                f"Session {session_id} existence check: {exists}",
                extra={"session_id": str(session_id)},
            )

            return exists

        except Exception as e:
            logger.error(
                f"Error checking session {session_id} existence: {e}",
                exc_info=True,
            )
            return False

    async def get_or_create_session(
        self, session_id: Optional[UUID] = None
    ) -> Conversation:
        """
        Get an existing session or create a new one.

        Args:
            session_id: Optional session UUID to retrieve

        Returns:
            Conversation: Existing or new conversation object
        """
        # If session_id provided, try to retrieve it
        if session_id:
            conversation = await self.get_session(session_id)
            if conversation:
                # Check if session is expired
                if conversation.status == SessionStatus.EXPIRED:
                    logger.info(
                        f"Session {session_id} is expired, creating new session"
                    )
                    conversation = Conversation()
                else:
                    # Update status to ACTIVE if it was IDLE
                    if conversation.status == SessionStatus.IDLE:
                        conversation.status = SessionStatus.ACTIVE

                    return conversation
            else:
                logger.info(
                    f"Session {session_id} not found, creating new session"
                )

        # Create new session
        conversation = Conversation()
        await self.create_session(conversation)

        logger.info(
            f"Created new session {conversation.session_id}",
            extra={"session_id": str(conversation.session_id)},
        )

        return conversation

    async def mark_session_idle(self, session_id: UUID) -> bool:
        """
        Mark a session as IDLE (inactive for >5 minutes).

        Args:
            session_id: Session UUID to mark as idle

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conversation = await self.get_session(session_id)
            if not conversation:
                logger.warning(f"Cannot mark non-existent session {session_id} as idle")
                return False

            conversation.status = SessionStatus.IDLE
            success = await self.update_session(conversation)

            if success:
                logger.info(
                    f"Marked session {session_id} as IDLE",
                    extra={"session_id": str(session_id)},
                )

            return success

        except Exception as e:
            logger.error(
                f"Error marking session {session_id} as idle: {e}",
                exc_info=True,
            )
            return False

    async def mark_session_expired(self, session_id: UUID) -> bool:
        """
        Mark a session as EXPIRED and delete it from Redis.

        Args:
            session_id: Session UUID to mark as expired

        Returns:
            bool: True if successful, False otherwise
        """
        try:
            conversation = await self.get_session(session_id)
            if not conversation:
                logger.warning(
                    f"Cannot mark non-existent session {session_id} as expired"
                )
                return False

            conversation.status = SessionStatus.EXPIRED

            # Delete the session from Redis
            success = await self.delete_session(session_id)

            if success:
                logger.info(
                    f"Marked session {session_id} as EXPIRED and deleted",
                    extra={"session_id": str(session_id)},
                )

            return success

        except Exception as e:
            logger.error(
                f"Error marking session {session_id} as expired: {e}",
                exc_info=True,
            )
            return False
