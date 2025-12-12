"""
Hotel Information Chatbot - Conversation Flow Integration Tests
Feature: 001-hotel-chatbot
User Story 3: Contextual Follow-ups

Integration tests for multi-turn conversation flows with context management.
Tests the complete flow from user input through NLP, context management, and response generation.
"""

import pytest
from typing import Optional
from unittest.mock import AsyncMock, Mock, patch
from uuid import UUID

from src.services.conversation_service import ConversationService
from src.models.query import IntentType
from src.models.hotel import Hotel, DataSource
from src.models.conversation import Conversation


@pytest.fixture
def conversation_service():
    """Fixture to provide ConversationService instance."""
    return ConversationService()


class TestMultiTurnConversationFlow:
    """
    Integration tests for multi-turn conversations with context.

    Tests complete conversation flows that span multiple exchanges,
    verifying that context is maintained and used correctly.
    """

    @pytest.mark.asyncio
    async def test_single_hotel_then_follow_up(self, conversation_service) -> None:
        """
        Test conversation flow: Ask about hotel → Follow-up question.

        Flow:
        1. User: "Tell me about Marriott Downtown"
        2. Bot: [Hotel information]
        3. User: "Does it have a pool?"
        4. Bot: [Same hotel information with context reference]

        Expected: Second query uses context from first query
        User Story 3: Basic contextual follow-up
        """
        # Mock hotel data
        mock_marriott = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown San Francisco",
            data_source=DataSource.SKYSCANNER,
            rating=4.5,
            amenities=["Pool", "Gym", "WiFi", "Restaurant"],
            price_range="$$$ (250-400 USD/night)"
        )

        session_id = None

        # First query: Ask about hotel
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott Downtown"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_marriott)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    initial_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=initial_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response1 = await conversation_service.process_message(
                        "Tell me about Marriott Downtown",
                        session_id=None
                    )

                    session_id = response1.session_id

                    # Verify first response
                    assert "Marriott Downtown" in response1.content
                    assert len(initial_session.current_context.last_mentioned_hotels) > 0
                    assert "Marriott Downtown San Francisco" in initial_session.current_context.last_mentioned_hotels

        # Second query: Follow-up question
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_marriott)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    # Use session with context from first query
                    mock_repo.get_or_create_session = AsyncMock(return_value=initial_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response2 = await conversation_service.process_message(
                        "Does it have a pool?",
                        session_id=session_id
                    )

                    # Verify second response uses context
                    assert "Marriott Downtown" in response2.content
                    assert response2.session_id == session_id

                    # Verify hotel service was called with hotel from context
                    mock_hotel_svc.get_hotel_info.assert_called_once_with(
                        "Marriott Downtown San Francisco"
                    )

    @pytest.mark.asyncio
    async def test_comparison_then_follow_up(self, conversation_service) -> None:
        """
        Test conversation flow: Compare hotels → Follow-up question.

        Flow:
        1. User: "Compare Marriott and Hilton"
        2. Bot: [Comparison table]
        3. User: "Tell me more about it"
        4. Bot: [Info about most recent hotel]

        Expected: Follow-up uses first hotel from comparison context
        User Story 3: Follow-ups after comparisons
        """
        # Mock hotel data
        mock_marriott = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5,
            amenities=["Pool", "Gym"]
        )

        mock_hilton = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.SKYSCANNER,
            rating=4.2,
            amenities=["WiFi", "Parking"]
        )

        # First query: Compare hotels
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott", "Hilton"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_multiple_hotels = AsyncMock(
                    return_value=[mock_marriott, mock_hilton]
                )

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    comparison_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=comparison_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response1 = await conversation_service.process_message(
                        "Compare Marriott and Hilton",
                        session_id=None
                    )

                    session_id = response1.session_id

                    # Verify both hotels in context
                    assert len(comparison_session.current_context.last_mentioned_hotels) == 2

        # Second query: Follow-up
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                # Should retrieve first hotel from context
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_marriott)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=comparison_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response2 = await conversation_service.process_message(
                        "Tell me more about it",
                        session_id=session_id
                    )

                    # Should use first hotel from comparison
                    first_hotel = comparison_session.current_context.last_mentioned_hotels[0]
                    mock_hotel_svc.get_hotel_info.assert_called_once_with(first_hotel)

    @pytest.mark.asyncio
    async def test_context_switches_between_hotels(self, conversation_service) -> None:
        """
        Test conversation flow with context switching.

        Flow:
        1. User: "Tell me about Marriott Downtown"
        2. Bot: [Marriott info]
        3. User: "Tell me about Hilton Garden Inn"
        4. Bot: [Hilton info]
        5. User: "What about the amenities?"
        6. Bot: [Hilton amenities - uses new context]

        Expected: Context updates when asking about different hotel
        User Story 3: Context updates on new queries
        """
        mock_marriott = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5
        )

        mock_hilton = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.SKYSCANNER,
            rating=4.2
        )

        session_id = None
        switch_session = Conversation()

        # First query: Marriott
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott Downtown"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_marriott)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=switch_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response1 = await conversation_service.process_message(
                        "Tell me about Marriott Downtown",
                        session_id=None
                    )
                    session_id = response1.session_id

        # Second query: Switch to Hilton
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Hilton Garden Inn"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hilton)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=switch_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response2 = await conversation_service.process_message(
                        "Tell me about Hilton Garden Inn",
                        session_id=session_id
                    )

                    # Verify context switched to Hilton
                    assert "Hilton Garden Inn" in switch_session.current_context.last_mentioned_hotels

        # Third query: Follow-up should use Hilton (new context)
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hilton)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=switch_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response3 = await conversation_service.process_message(
                        "What about the amenities?",
                        session_id=session_id
                    )

                    # Should use Hilton, not Marriott
                    current_hotel = switch_session.current_context.last_mentioned_hotels[0]
                    assert "Hilton" in current_hotel
                    mock_hotel_svc.get_hotel_info.assert_called_once_with(current_hotel)

    @pytest.mark.asyncio
    async def test_follow_up_without_context_handled_gracefully(self, conversation_service) -> None:
        """
        Test follow-up question without prior context.

        Flow:
        1. User: "Does it have a pool?" (no context)
        2. Bot: [Error asking user to specify hotel]

        Expected: Graceful error message when no context available
        User Story 3: Handle missing context
        """
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'session_repository') as mock_repo:
                new_session = Conversation()
                mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                mock_repo.update_session = AsyncMock(return_value=True)

                response = await conversation_service.process_message(
                    "Does it have a pool?",
                    session_id=None
                )

                # Should ask for clarification
                content_lower = response.content.lower()
                assert ("not sure" in content_lower or
                        "which hotel" in content_lower or
                        "specify" in content_lower), \
                    "Should ask user to specify hotel when no context available"

    @pytest.mark.asyncio
    async def test_multiple_follow_ups_in_sequence(self, conversation_service) -> None:
        """
        Test multiple follow-up questions in sequence.

        Flow:
        1. User: "Tell me about Marriott Downtown"
        2. Bot: [Marriott info]
        3. User: "Does it have a pool?"
        4. Bot: [Marriott info]
        5. User: "What about parking?"
        6. Bot: [Marriott info]
        7. User: "How much does it cost?"
        8. Bot: [Marriott info]

        Expected: All follow-ups use same context
        User Story 3: Chain of follow-up questions
        """
        mock_marriott = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5,
            amenities=["Pool", "Parking", "Gym"],
            price_range="$$$ (250-400 USD/night)"
        )

        chain_session = Conversation()
        session_id = None

        # Initial query
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott Downtown"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_marriott)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=chain_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(
                        "Tell me about Marriott Downtown",
                        session_id=None
                    )
                    session_id = response.session_id

        # Follow-up chain
        follow_up_questions = [
            "Does it have a pool?",
            "What about parking?",
            "How much does it cost?"
        ]

        for question in follow_up_questions:
            with patch.object(conversation_service, 'nlp_service') as mock_nlp:
                mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
                mock_nlp.extract_hotel_names = Mock(return_value=[])

                with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                    mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_marriott)

                    with patch.object(conversation_service, 'session_repository') as mock_repo:
                        mock_repo.get_or_create_session = AsyncMock(return_value=chain_session)
                        mock_repo.update_session = AsyncMock(return_value=True)

                        response = await conversation_service.process_message(
                            question,
                            session_id=session_id
                        )

                        # All should reference Marriott
                        assert "Marriott Downtown" in response.content
                        mock_hotel_svc.get_hotel_info.assert_called_once_with("Marriott Downtown")

    @pytest.mark.asyncio
    async def test_session_persistence_across_queries(self, conversation_service) -> None:
        """
        Test that session ID persists across multiple queries.

        Expected: Same session_id returned for all queries in conversation
        User Story 3: Session continuity
        """
        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="test-001",
            name="Test Hotel",
            data_source=DataSource.SKYSCANNER,
            rating=4.0
        )

        persist_session = Conversation()
        session_id = None

        # First query
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Test Hotel"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=persist_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response1 = await conversation_service.process_message(
                        "Tell me about Test Hotel",
                        session_id=None
                    )
                    session_id = response1.session_id

        # Second query with same session
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=persist_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response2 = await conversation_service.process_message(
                        "Tell me more",
                        session_id=session_id
                    )

                    # Session ID should persist
                    assert response2.session_id == session_id
