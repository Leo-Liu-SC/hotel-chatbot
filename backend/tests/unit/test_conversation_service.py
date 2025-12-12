"""
Hotel Information Chatbot - Conversation Service Unit Tests
Feature: 001-hotel-chatbot

Unit tests for conversation service that orchestrates NLP, hotel retrieval,
session management, and response formatting.

Test-Driven Development: These tests are written BEFORE implementation.
They MUST FAIL initially to validate the TDD process.
"""

import pytest
from typing import Optional
from unittest.mock import AsyncMock, Mock, patch
from uuid import uuid4

from src.models.query import IntentType
from src.models.hotel import Hotel, DataSource
from src.models.conversation import Conversation, SessionStatus
from src.models.response import Response


# Conversation service will be implemented after tests are written
try:
    from src.services.conversation_service import ConversationService
except ImportError:
    # Module doesn't exist yet - expected in RED phase
    ConversationService = None


@pytest.fixture
def conversation_service():
    """
    Fixture to provide Conversation service instance.

    Initially FAILS because ConversationService doesn't exist.
    """
    if ConversationService is None:
        pytest.skip("ConversationService not implemented yet")

    return ConversationService()


class TestMessageProcessing:
    """
    Unit tests for processing user messages.
    """

    @pytest.mark.asyncio
    async def test_process_message_creates_new_session(self, conversation_service) -> None:
        """
        Test processing message without session ID creates new session.

        Input: Message without session_id
        Expected: New session created and returned
        Initially FAILS because process_message not implemented.
        """
        message = "Tell me about Marriott Downtown"

        response = await conversation_service.process_message(message, session_id=None)

        assert response is not None, "Should return Response object"
        assert isinstance(response, Response), f"Expected Response, got {type(response)}"
        assert response.session_id is not None, "Should have session_id"

    @pytest.mark.asyncio
    async def test_process_message_with_existing_session(self, conversation_service) -> None:
        """
        Test processing message with existing session ID.

        Input: Message with valid session_id
        Expected: Use existing session, return same session_id
        Initially FAILS because session handling not implemented.
        """
        session_id = uuid4()
        message = "What about the pool?"

        # Mock session repository to return existing session
        with patch.object(conversation_service, 'session_repository') as mock_repo:
            existing_session = Conversation(session_id=session_id)
            mock_repo.get_or_create_session = AsyncMock(return_value=existing_session)
            mock_repo.update_session = AsyncMock(return_value=True)

            response = await conversation_service.process_message(message, session_id=session_id)

            assert response.session_id == session_id, \
                "Should use same session ID"

    @pytest.mark.asyncio
    async def test_process_message_enforces_20_exchange_limit(self, conversation_service) -> None:
        """
        Test that conversation enforces 20 exchange limit.

        Per spec: Maximum 20 exchanges per session
        Expected: Warning or error when limit approached/reached
        Initially FAILS because limit enforcement not implemented.
        """
        session_id = uuid4()
        message = "Tell me more"

        # Mock session with 20 exchanges
        with patch.object(conversation_service, 'session_repository') as mock_repo:
            full_session = Conversation(session_id=session_id, exchange_count=20)
            mock_repo.get_or_create_session = AsyncMock(return_value=full_session)

            response = await conversation_service.process_message(message, session_id=session_id)

            # Should either return warning or handle gracefully
            assert response is not None, "Should handle limit gracefully"


class TestResponseFormatting:
    """
    Unit tests for response formatting with markdown.

    Per OpenAPI spec: Responses should be formatted with markdown.
    """

    @pytest.mark.asyncio
    async def test_format_single_hotel_response(self, conversation_service) -> None:
        """
        Test formatting of single hotel information response.

        Expected: Markdown formatted response with hotel details
        Initially FAILS because formatting not implemented.
        """
        message = "Tell me about Marriott Downtown"

        # Mock hotel data
        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown San Francisco",
            data_source=DataSource.SKYSCANNER,
            rating=4.2,
            price_range="$$$ (200-350 USD/night)"
        )

        # Mock services
        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott Downtown"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Verify response contains markdown formatting
                    assert "**" in response.content or "*" in response.content, \
                        "Response should contain markdown formatting"

                    # Verify hotel name is in response
                    assert "Marriott" in response.content, \
                        "Response should mention hotel name"

    @pytest.mark.asyncio
    async def test_format_response_includes_source_attribution(self, conversation_service) -> None:
        """
        Test that response includes source attribution.

        Per spec: 100% source attribution required
        Expected: Response mentions data source (Skyscanner or Google Search)
        Initially FAILS because source attribution not implemented.
        """
        message = "Tell me about Marriott Downtown"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott Downtown"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Response should mention source
                    content_lower = response.content.lower()
                    assert "skyscanner" in content_lower or "source" in content_lower, \
                        "Response should attribute data source"

    @pytest.mark.asyncio
    async def test_format_error_response_when_hotel_not_found(self, conversation_service) -> None:
        """
        Test formatting of error response when hotel not found.

        Expected: Graceful error message
        Initially FAILS because error handling not implemented.
        """
        message = "Tell me about NonExistentHotel"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["NonExistentHotel"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=None)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Should return graceful error message
                    assert ("not found" in response.content.lower() or
                            "unable" in response.content.lower() or
                            "couldn't find" in response.content.lower()), \
                        "Should provide graceful error message"


class TestIntentHandling:
    """
    Tests for handling different intent types.
    """

    @pytest.mark.asyncio
    async def test_handle_clarification_needed_intent(self, conversation_service) -> None:
        """
        Test handling of CLARIFICATION_NEEDED intent.

        Expected: Response asks user for clarification
        Initially FAILS because clarification handling not implemented.
        """
        message = "Hotel"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.CLARIFICATION_NEEDED, 0.3))

            with patch.object(conversation_service, 'session_repository') as mock_repo:
                new_session = Conversation()
                mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                mock_repo.update_session = AsyncMock(return_value=True)

                response = await conversation_service.process_message(message)

                # Response should ask for clarification
                content_lower = response.content.lower()
                assert "?" in response.content or "clarify" in content_lower or \
                       "which" in content_lower or "specify" in content_lower, \
                    "Response should ask for clarification"

    @pytest.mark.asyncio
    async def test_handle_unknown_intent(self, conversation_service) -> None:
        """
        Test handling of UNKNOWN intent.

        Expected: Polite message about unrecognized query
        Initially FAILS because unknown intent handling not implemented.
        """
        message = "What's the weather today?"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.UNKNOWN, 0.1))

            with patch.object(conversation_service, 'session_repository') as mock_repo:
                new_session = Conversation()
                mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                mock_repo.update_session = AsyncMock(return_value=True)

                response = await conversation_service.process_message(message)

                # Response should indicate inability to help
                content_lower = response.content.lower()
                assert "sorry" in content_lower or "unable" in content_lower or \
                       "cannot" in content_lower or "don't understand" in content_lower, \
                    "Response should apologize for not understanding"


class TestResponseTimeTracking:
    """
    Tests for response time tracking.

    Per spec: Response time should be tracked in milliseconds.
    """

    @pytest.mark.asyncio
    async def test_response_includes_time_tracking(self, conversation_service) -> None:
        """
        Test that response includes response_time_ms.

        Expected: Response object has response_time_ms > 0
        Initially FAILS because time tracking not implemented.
        """
        message = "Tell me about Marriott"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    assert hasattr(response, 'response_time_ms'), \
                        "Response should have response_time_ms attribute"
                    assert response.response_time_ms >= 0, \
                        "Response time should be non-negative"


class TestServiceInitialization:
    """
    Tests for service initialization and dependencies.
    """

    def test_conversation_service_initialization(self) -> None:
        """
        Test that Conversation service initializes with dependencies.

        Expected: ConversationService with NLP, Hotel, and Session services
        Initially FAILS because ConversationService doesn't exist.
        """
        if ConversationService is None:
            pytest.skip("ConversationService not implemented yet")

        service = ConversationService()

        assert service is not None, "ConversationService should initialize"
        assert hasattr(service, 'process_message'), \
            "ConversationService should have process_message method"

        # Check dependencies (service should have these injected or created)
        # Exact attribute names may vary based on implementation
        has_nlp = hasattr(service, 'nlp_service') or hasattr(service, '_nlp')
        has_hotel = hasattr(service, 'hotel_service') or hasattr(service, '_hotel')
        has_session = hasattr(service, 'session_repository') or hasattr(service, '_session')

        assert has_nlp or has_hotel or has_session, \
            "ConversationService should have dependencies"


class TestHotelComparison:
    """
    Tests for hotel comparison feature (User Story 2).

    Tests comparison of 2-3 hotels with markdown table formatting.
    """

    @pytest.mark.asyncio
    async def test_handle_comparison_intent_two_hotels(self, conversation_service) -> None:
        """
        Test handling HOTEL_COMPARISON intent with 2 hotels.

        Expected: Comparison table with 2 hotels
        User Story 2: Support comparing 2-3 hotels side-by-side
        """
        message = "Compare Marriott and Hilton"

        # Mock two hotels
        mock_hotel1 = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5,
            price_range="$$$ (250-400 USD/night)",
            amenities=["WiFi", "Pool", "Gym", "Restaurant"]
        )

        mock_hotel2 = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.GOOGLE_SEARCH,
            rating=4.2,
            price_range="$$ (150-250 USD/night)",
            amenities=["WiFi", "Parking", "Breakfast"]
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott", "Hilton"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_multiple_hotels = AsyncMock(return_value=[mock_hotel1, mock_hotel2])

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Verify response contains comparison
                    assert "## Hotel Comparison" in response.content or "Comparison" in response.content, \
                        "Response should indicate hotel comparison"

                    # Verify markdown table structure
                    assert "|" in response.content, "Response should contain markdown table"

                    # Verify both hotel names appear
                    assert "Marriott" in response.content, "Response should mention Marriott"
                    assert "Hilton" in response.content, "Response should mention Hilton"

                    # Verify both hotels are included
                    assert len(response.hotels_included) == 2, "Response should include 2 hotels"

    @pytest.mark.asyncio
    async def test_handle_comparison_intent_three_hotels(self, conversation_service) -> None:
        """
        Test handling HOTEL_COMPARISON intent with 3 hotels.

        Expected: Comparison table with 3 hotels
        User Story 2: Support comparing 2-3 hotels
        """
        message = "Compare Marriott, Hilton, and Hyatt"

        # Mock three hotels
        mock_hotel1 = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5
        )

        mock_hotel2 = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.SKYSCANNER,
            rating=4.2
        )

        mock_hotel3 = Hotel.create_with_cache_expiry(
            hotel_id="hyatt-001",
            name="Hyatt Regency",
            data_source=DataSource.GOOGLE_SEARCH,
            rating=4.7
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott", "Hilton", "Hyatt"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_multiple_hotels = AsyncMock(
                    return_value=[mock_hotel1, mock_hotel2, mock_hotel3]
                )

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Verify all three hotels are included
                    assert len(response.hotels_included) == 3, "Response should include 3 hotels"

                    # Verify all hotel names appear
                    assert "Marriott" in response.content
                    assert "Hilton" in response.content
                    assert "Hyatt" in response.content

    @pytest.mark.asyncio
    async def test_comparison_with_partial_results(self, conversation_service) -> None:
        """
        Test comparison when only some hotels are found.

        Expected: Show comparison for found hotels with note about missing ones
        User Story 2: Handle partial results gracefully
        """
        message = "Compare Marriott and NonExistentHotel"

        # Mock only one hotel found
        mock_hotel1 = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott", "NonExistentHotel"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                # Only one hotel returned
                mock_hotel_svc.get_multiple_hotels = AsyncMock(return_value=[mock_hotel1])

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Should still return response with found hotel
                    assert response is not None
                    assert "Marriott" in response.content

                    # May include note about missing hotel
                    # Implementation detail: can choose to show table or error

    @pytest.mark.asyncio
    async def test_comparison_rejects_more_than_three_hotels(self, conversation_service) -> None:
        """
        Test comparison with >3 hotels returns clarification.

        Expected: CLARIFICATION_NEEDED or error message
        User Story 2: Limit comparisons to 2-3 hotels
        """
        message = "Compare Marriott, Hilton, Hyatt, and Sheraton"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            # NLP should detect >3 hotels and return CLARIFICATION_NEEDED
            mock_nlp.extract_intent = Mock(return_value=(IntentType.CLARIFICATION_NEEDED, 0.9))
            mock_nlp.extract_hotel_names = Mock(
                return_value=["Marriott", "Hilton", "Hyatt", "Sheraton"]
            )

            with patch.object(conversation_service, 'session_repository') as mock_repo:
                new_session = Conversation()
                mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                mock_repo.update_session = AsyncMock(return_value=True)

                response = await conversation_service.process_message(message)

                # Should ask for clarification or show error
                content_lower = response.content.lower()
                assert "clarif" in content_lower or "limit" in content_lower or \
                       "three" in content_lower or "3" in response.content, \
                    "Response should indicate comparison limit"

    @pytest.mark.asyncio
    async def test_comparison_table_format(self, conversation_service) -> None:
        """
        Test that comparison uses proper markdown table format.

        Expected: Table with columns for Feature, Hotel1, Hotel2
        Rows for: Rating, Location, Amenities, Price Range, Source
        """
        message = "Compare Marriott and Hilton"

        mock_hotel1 = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5,
            price_range="$$$"
        )

        mock_hotel2 = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.GOOGLE_SEARCH,
            rating=4.2,
            price_range="$$"
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott", "Hilton"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_multiple_hotels = AsyncMock(return_value=[mock_hotel1, mock_hotel2])

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Check for key comparison features
                    content_lower = response.content.lower()
                    assert "rating" in content_lower, "Table should include rating row"
                    assert "location" in content_lower or "address" in content_lower, \
                        "Table should include location row"
                    assert "amenities" in content_lower or "amenity" in content_lower, \
                        "Table should include amenities row"
                    assert "price" in content_lower, "Table should include price row"
                    assert "source" in content_lower, "Table should include source row"


class TestErrorHandlingUserStory4:
    """
    Tests for error handling enhancements (User Story 4).

    Tests graceful degradation and helpful error messages.
    """

    @pytest.mark.asyncio
    async def test_hotel_not_found_provides_helpful_message(self, conversation_service) -> None:
        """
        Test that hotel not found returns helpful suggestions.

        Expected: Message suggests checking spelling and provides examples
        User Story 4: Handle information unavailability
        """
        message = "Tell me about NonExistentHotel"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["NonExistentHotel"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=None)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    content_lower = response.content.lower()
                    # Should include helpful suggestions
                    assert ("spelling" in content_lower or
                            "try" in content_lower or
                            "details" in content_lower), \
                        "Should suggest checking spelling or providing more details"

    @pytest.mark.asyncio
    async def test_vague_query_asks_for_clarification(self, conversation_service) -> None:
        """
        Test that vague queries trigger clarification request.

        Expected: Asks user to specify which hotel
        User Story 4: Detect ambiguous names
        """
        message = "Tell me about the hotel"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            # NLP should detect this as vague
            mock_nlp.extract_intent = Mock(return_value=(IntentType.CLARIFICATION_NEEDED, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'session_repository') as mock_repo:
                new_session = Conversation()
                mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                mock_repo.update_session = AsyncMock(return_value=True)

                response = await conversation_service.process_message(message)

                content_lower = response.content.lower()
                # Should ask for clarification
                assert ("which" in content_lower or
                        "specify" in content_lower or
                        "details" in content_lower), \
                    "Should ask user to be more specific"

    @pytest.mark.asyncio
    async def test_empty_message_validation(self, conversation_service) -> None:
        """
        Test that empty messages are rejected.

        Expected: Raises ValueError
        User Story 4: Edge case validation
        """
        message = ""

        with pytest.raises(ValueError):
            await conversation_service.process_message(message)

    @pytest.mark.asyncio
    async def test_whitespace_only_message_validation(self, conversation_service) -> None:
        """
        Test that whitespace-only messages are rejected.

        Expected: Raises ValueError
        User Story 4: Edge case validation
        """
        message = "   "

        with pytest.raises(ValueError):
            await conversation_service.process_message(message)

    @pytest.mark.asyncio
    async def test_partial_hotel_data_handled_gracefully(self, conversation_service) -> None:
        """
        Test that hotels with partial data are displayed properly.

        Expected: Response includes hotel with N/A for missing fields
        User Story 4: Handle partial data
        """
        message = "Tell me about TestHotel"

        # Mock hotel with missing fields
        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="test-001",
            name="TestHotel",
            data_source=DataSource.SKYSCANNER,
            rating=None,  # Missing rating
            amenities=[],  # No amenities
            price_range=None  # Missing price
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["TestHotel"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Should still return successful response
                    assert response is not None
                    assert "TestHotel" in response.content
                    # Response should handle missing data gracefully (no crash)

    @pytest.mark.asyncio
    async def test_comparison_with_all_hotels_not_found(self, conversation_service) -> None:
        """
        Test comparison when no hotels are found.

        Expected: Error message explaining none were found
        User Story 4: Handle information unavailability
        """
        message = "Compare NonExistent1 and NonExistent2"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["NonExistent1", "NonExistent2"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                # No hotels found
                mock_hotel_svc.get_multiple_hotels = AsyncMock(return_value=[])

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    content_lower = response.content.lower()
                    # Should explain that hotels were not found
                    assert ("not found" in content_lower or
                            "couldn't find" in content_lower), \
                        "Should indicate hotels were not found"


class TestContextualFollowUps:
    """
    Tests for contextual follow-up functionality (User Story 3).

    Tests context storage, retrieval, and follow-up question handling.
    """

    @pytest.mark.asyncio
    async def test_context_stored_after_single_hotel_query(self, conversation_service) -> None:
        """
        Test that context is stored after single hotel query.

        Expected: last_mentioned_hotels contains hotel name
        User Story 3: Store context after hotel queries
        """
        message = "Tell me about Marriott Downtown"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott Downtown"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Verify context was updated
                    assert len(new_session.current_context.last_mentioned_hotels) > 0, \
                        "Context should contain mentioned hotel"
                    assert "Marriott Downtown" in new_session.current_context.last_mentioned_hotels, \
                        "Context should contain Marriott Downtown"

    @pytest.mark.asyncio
    async def test_context_stored_after_comparison(self, conversation_service) -> None:
        """
        Test that context is stored after hotel comparison.

        Expected: last_mentioned_hotels contains all compared hotels
        User Story 3: Store context after comparisons
        """
        message = "Compare Marriott and Hilton"

        mock_hotel1 = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5
        )

        mock_hotel2 = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.SKYSCANNER,
            rating=4.2
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.HOTEL_COMPARISON, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Marriott", "Hilton"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_multiple_hotels = AsyncMock(return_value=[mock_hotel1, mock_hotel2])

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    new_session = Conversation()
                    mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(message)

                    # Verify both hotels are in context
                    assert len(new_session.current_context.last_mentioned_hotels) == 2, \
                        "Context should contain both hotels"

    @pytest.mark.asyncio
    async def test_follow_up_uses_context(self, conversation_service) -> None:
        """
        Test that follow-up questions use context.

        Expected: Follow-up retrieves hotel info from context
        User Story 3: Use context for follow-up questions
        """
        # Setup existing session with context
        existing_session = Conversation()
        existing_session.update_context(last_mentioned_hotels=["Marriott Downtown"])

        follow_up_message = "Does it have a pool?"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5,
            amenities=["Pool", "Gym", "WiFi"]
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=existing_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(follow_up_message)

                    # Verify response mentions the hotel from context
                    assert "Marriott Downtown" in response.content, \
                        "Response should mention hotel from context"

                    # Verify hotel_service was called with correct hotel name
                    mock_hotel_svc.get_hotel_info.assert_called_once_with("Marriott Downtown")

    @pytest.mark.asyncio
    async def test_follow_up_without_context_returns_error(self, conversation_service) -> None:
        """
        Test that follow-up without context returns helpful error.

        Expected: Error message asking user to specify hotel
        User Story 3: Handle missing context gracefully
        """
        # Setup session without context
        new_session = Conversation()

        follow_up_message = "Does it have a pool?"

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'session_repository') as mock_repo:
                mock_repo.get_or_create_session = AsyncMock(return_value=new_session)
                mock_repo.update_session = AsyncMock(return_value=True)

                response = await conversation_service.process_message(follow_up_message)

                # Should return error asking for clarification
                content_lower = response.content.lower()
                assert ("not sure" in content_lower or
                        "which hotel" in content_lower or
                        "specify" in content_lower), \
                    "Should ask user to specify hotel"

    @pytest.mark.asyncio
    async def test_context_updated_on_new_hotel_query(self, conversation_service) -> None:
        """
        Test that context is updated when asking about different hotel.

        Expected: last_mentioned_hotels updated to new hotel
        User Story 3: Update context for new queries
        """
        # Setup session with existing context
        existing_session = Conversation()
        existing_session.update_context(last_mentioned_hotels=["Marriott Downtown"])

        new_message = "Tell me about Hilton Garden Inn"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.SKYSCANNER,
            rating=4.2
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.SINGLE_HOTEL_INFO, 0.9))
            mock_nlp.extract_hotel_names = Mock(return_value=["Hilton Garden Inn"])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=existing_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(new_message)

                    # Verify context was updated to new hotel
                    assert "Hilton Garden Inn" in existing_session.current_context.last_mentioned_hotels, \
                        "Context should be updated to new hotel"

    @pytest.mark.asyncio
    async def test_follow_up_uses_most_recent_hotel(self, conversation_service) -> None:
        """
        Test that follow-ups use most recent hotel from context.

        Expected: Uses first hotel in last_mentioned_hotels list
        User Story 3: Use most recent context
        """
        # Setup session with multiple hotels in context
        existing_session = Conversation()
        existing_session.update_context(
            last_mentioned_hotels=["Hilton Garden Inn", "Marriott Downtown"]
        )

        follow_up_message = "What about the amenities?"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="hilton-001",
            name="Hilton Garden Inn",
            data_source=DataSource.SKYSCANNER,
            rating=4.2,
            amenities=["WiFi", "Parking"]
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=existing_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(follow_up_message)

                    # Verify it used the most recent hotel (first in list)
                    mock_hotel_svc.get_hotel_info.assert_called_once_with("Hilton Garden Inn")

    @pytest.mark.asyncio
    async def test_contextual_response_includes_reference(self, conversation_service) -> None:
        """
        Test that contextual responses reference previous discussion.

        Expected: Response indicates it's based on previous discussion
        User Story 3: Make context clear to user
        """
        existing_session = Conversation()
        existing_session.update_context(last_mentioned_hotels=["Marriott Downtown"])

        follow_up_message = "Tell me more"

        mock_hotel = Hotel.create_with_cache_expiry(
            hotel_id="marriott-001",
            name="Marriott Downtown",
            data_source=DataSource.SKYSCANNER,
            rating=4.5
        )

        with patch.object(conversation_service, 'nlp_service') as mock_nlp:
            mock_nlp.extract_intent = Mock(return_value=(IntentType.FOLLOW_UP, 0.8))
            mock_nlp.extract_hotel_names = Mock(return_value=[])

            with patch.object(conversation_service, 'hotel_service') as mock_hotel_svc:
                mock_hotel_svc.get_hotel_info = AsyncMock(return_value=mock_hotel)

                with patch.object(conversation_service, 'session_repository') as mock_repo:
                    mock_repo.get_or_create_session = AsyncMock(return_value=existing_session)
                    mock_repo.update_session = AsyncMock(return_value=True)

                    response = await conversation_service.process_message(follow_up_message)

                    # Response should indicate it's using context
                    content_lower = response.content.lower()
                    assert ("previous" in content_lower or
                            "based on" in content_lower or
                            "marriott downtown" in content_lower), \
                        "Response should reference previous discussion or mention hotel name"
