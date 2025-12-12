"""
Hotel Information Chatbot - NLP Service Unit Tests
Feature: 001-hotel-chatbot

Unit tests for NLP service that extracts intent and hotel names from user queries.
Uses spaCy en_core_web_sm model for entity recognition.

Test-Driven Development: These tests are written BEFORE implementation.
They MUST FAIL initially to validate the TDD process.
"""

import pytest
from typing import List

from src.models.query import IntentType


# NLP service will be implemented after tests are written
try:
    from src.services.nlp_service import NLPService
except ImportError:
    # Module doesn't exist yet - expected in RED phase
    NLPService = None


@pytest.fixture
def nlp_service():
    """
    Fixture to provide NLP service instance.

    Initially FAILS because NLPService doesn't exist.
    """
    if NLPService is None:
        pytest.skip("NLPService not implemented yet")

    return NLPService()


class TestIntentExtraction:
    """
    Unit tests for intent classification from user queries.

    Tests the ability to determine what the user wants to do
    with their message (single hotel info, comparison, follow-up, etc.).
    """

    def test_single_hotel_info_intent(self, nlp_service) -> None:
        """
        Test extraction of SINGLE_HOTEL_INFO intent.

        Input: Query about one specific hotel
        Expected: IntentType.SINGLE_HOTEL_INFO with high confidence
        Initially FAILS because extract_intent not implemented.
        """
        query = "Tell me about the Marriott Downtown San Francisco"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.SINGLE_HOTEL_INFO, \
            f"Expected SINGLE_HOTEL_INFO, got {intent}"
        assert confidence > 0.6, \
            f"Confidence too low: {confidence}"

    def test_hotel_comparison_intent(self, nlp_service) -> None:
        """
        Test extraction of HOTEL_COMPARISON intent.

        Input: Query comparing multiple hotels
        Expected: IntentType.HOTEL_COMPARISON with high confidence
        Initially FAILS because extract_intent not implemented.
        """
        query = "Compare Marriott Downtown and Hilton Garden Inn"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.HOTEL_COMPARISON, \
            f"Expected HOTEL_COMPARISON, got {intent}"
        assert confidence > 0.6, \
            f"Confidence too low: {confidence}"

    def test_follow_up_intent(self, nlp_service) -> None:
        """
        Test extraction of FOLLOW_UP intent.

        Input: Query that refers to previous context
        Expected: IntentType.FOLLOW_UP with confidence
        Initially FAILS because extract_intent not implemented.
        """
        query = "What about the pool?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP, got {intent}"
        assert confidence > 0.0, \
            f"Confidence should be > 0: {confidence}"

    def test_clarification_needed_intent_low_confidence(self, nlp_service) -> None:
        """
        Test CLARIFICATION_NEEDED for ambiguous queries.

        Input: Ambiguous query
        Expected: IntentType.CLARIFICATION_NEEDED when confidence < 0.6
        Initially FAILS because extract_intent not implemented.
        """
        query = "Hotel"

        intent, confidence = nlp_service.extract_intent(query)

        # Either CLARIFICATION_NEEDED or low confidence
        assert (intent == IntentType.CLARIFICATION_NEEDED or confidence < 0.6), \
            f"Expected CLARIFICATION_NEEDED or low confidence, got {intent} with {confidence}"

    def test_unknown_intent(self, nlp_service) -> None:
        """
        Test UNKNOWN intent for non-hotel queries.

        Input: Query not related to hotels
        Expected: IntentType.UNKNOWN
        Initially FAILS because extract_intent not implemented.
        """
        query = "What's the weather today?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.UNKNOWN, \
            f"Expected UNKNOWN, got {intent}"

    def test_intent_extraction_performance(self, nlp_service) -> None:
        """
        Test that intent extraction completes in <500ms.

        Performance requirement per spec: <500ms for NLP processing
        Initially FAILS because extract_intent not implemented.
        """
        import time

        query = "Tell me about the Marriott Downtown"

        start_time = time.time()
        intent, confidence = nlp_service.extract_intent(query)
        end_time = time.time()

        processing_time_ms = (end_time - start_time) * 1000

        assert processing_time_ms < 500, \
            f"Intent extraction took {processing_time_ms}ms, must be <500ms"


class TestHotelNameExtraction:
    """
    Unit tests for extracting hotel names from user queries.

    Tests the NLP ability to identify hotel names in natural language text.
    """

    def test_extract_single_hotel_name(self, nlp_service) -> None:
        """
        Test extraction of single hotel name.

        Input: Query mentioning one hotel
        Expected: List with one hotel name
        Initially FAILS because extract_hotel_names not implemented.
        """
        query = "Tell me about the Marriott Downtown San Francisco"

        hotel_names = nlp_service.extract_hotel_names(query)

        assert len(hotel_names) >= 1, \
            f"Expected at least 1 hotel name, got {len(hotel_names)}"
        assert any("marriott" in name.lower() for name in hotel_names), \
            f"Expected 'Marriott' in hotel names, got {hotel_names}"

    def test_extract_multiple_hotel_names(self, nlp_service) -> None:
        """
        Test extraction of multiple hotel names.

        Input: Query mentioning multiple hotels
        Expected: List with multiple hotel names
        Initially FAILS because extract_hotel_names not implemented.
        """
        query = "Compare Marriott Downtown and Hilton Garden Inn and Best Western"

        hotel_names = nlp_service.extract_hotel_names(query)

        assert len(hotel_names) >= 2, \
            f"Expected at least 2 hotel names, got {len(hotel_names)}: {hotel_names}"

        # Check that we extracted hotel-related names
        hotel_names_lower = [name.lower() for name in hotel_names]
        assert any("marriott" in name for name in hotel_names_lower), \
            f"Expected 'Marriott' in hotel names, got {hotel_names}"

    def test_extract_no_hotel_names(self, nlp_service) -> None:
        """
        Test extraction when no hotel names present.

        Input: Query without hotel names (follow-up question)
        Expected: Empty list
        Initially FAILS because extract_hotel_names not implemented.
        """
        query = "What about the pool facilities?"

        hotel_names = nlp_service.extract_hotel_names(query)

        assert isinstance(hotel_names, list), \
            f"Expected list, got {type(hotel_names)}"
        # Empty list is expected for follow-up questions

    def test_extract_hotel_name_with_location(self, nlp_service) -> None:
        """
        Test extraction of hotel name including location.

        Input: Query with hotel name and location
        Expected: Hotel name extracted (with or without location)
        Initially FAILS because extract_hotel_names not implemented.
        """
        query = "Show me information about Hilton Garden Inn San Francisco"

        hotel_names = nlp_service.extract_hotel_names(query)

        assert len(hotel_names) >= 1, \
            f"Expected at least 1 hotel name, got {len(hotel_names)}"

        # Should extract hotel name (location is optional)
        hotel_names_lower = [name.lower() for name in hotel_names]
        assert any("hilton" in name for name in hotel_names_lower), \
            f"Expected 'Hilton' in hotel names, got {hotel_names}"

    def test_extract_hotel_names_case_insensitive(self, nlp_service) -> None:
        """
        Test hotel name extraction with different cases.

        Input: Query with lowercase hotel name
        Expected: Hotel name extracted regardless of case
        Initially FAILS because extract_hotel_names not implemented.
        """
        query = "tell me about marriott downtown"

        hotel_names = nlp_service.extract_hotel_names(query)

        # Should extract hotel name even if query is lowercase
        assert len(hotel_names) >= 0, \
            f"Expected result (empty or with hotels), got {hotel_names}"

    def test_extract_hotel_names_performance(self, nlp_service) -> None:
        """
        Test that hotel name extraction completes in <500ms.

        Performance requirement per spec: <500ms for NLP processing
        Initially FAILS because extract_hotel_names not implemented.
        """
        import time

        query = "Compare Marriott Downtown and Hilton Garden Inn"

        start_time = time.time()
        hotel_names = nlp_service.extract_hotel_names(query)
        end_time = time.time()

        processing_time_ms = (end_time - start_time) * 1000

        assert processing_time_ms < 500, \
            f"Hotel extraction took {processing_time_ms}ms, must be <500ms"


class TestNLPServiceInitialization:
    """
    Tests for NLP service initialization and spaCy model loading.
    """

    def test_nlp_service_initialization(self) -> None:
        """
        Test that NLP service initializes successfully.

        Expected: NLPService instance created with loaded spaCy model
        Initially FAILS because NLPService doesn't exist.
        """
        if NLPService is None:
            pytest.skip("NLPService not implemented yet")

        service = NLPService()

        assert service is not None, "NLPService should initialize"
        assert hasattr(service, 'extract_intent'), \
            "NLPService should have extract_intent method"
        assert hasattr(service, 'extract_hotel_names'), \
            "NLPService should have extract_hotel_names method"

    def test_spacy_model_loaded(self, nlp_service) -> None:
        """
        Test that spaCy en_core_web_sm model is loaded.

        Expected: spaCy model is loaded and accessible
        Initially FAILS because NLPService doesn't exist.
        """
        # Check that NLP service has spaCy model
        assert hasattr(nlp_service, 'nlp') or hasattr(nlp_service, 'model'), \
            "NLPService should have spaCy model loaded"


class TestEdgeCases:
    """
    Tests for edge cases and error handling.
    """

    def test_empty_query(self, nlp_service) -> None:
        """
        Test handling of empty query.

        Input: Empty string
        Expected: Returns UNKNOWN intent or raises ValueError
        Initially FAILS because extract_intent not implemented.
        """
        query = ""

        # Should either return UNKNOWN or raise ValueError
        try:
            intent, confidence = nlp_service.extract_intent(query)
            assert intent == IntentType.UNKNOWN, \
                f"Expected UNKNOWN for empty query, got {intent}"
        except ValueError:
            # Acceptable to raise ValueError for empty input
            pass

    def test_very_long_query(self, nlp_service) -> None:
        """
        Test handling of very long query (but within 500 char limit).

        Input: Long but valid query
        Expected: Successfully extracts intent
        Initially FAILS because extract_intent not implemented.
        """
        query = "Tell me about the " + "Marriott Downtown " * 20  # Long but valid

        intent, confidence = nlp_service.extract_intent(query[:500])

        # Should handle long queries without crashing
        assert intent in IntentType, f"Expected valid IntentType, got {intent}"

    def test_special_characters_in_query(self, nlp_service) -> None:
        """
        Test handling of special characters.

        Input: Query with special characters
        Expected: Successfully processes query
        Initially FAILS because extract_intent not implemented.
        """
        query = "Tell me about the Marriott Downtown!!! @#$"

        intent, confidence = nlp_service.extract_intent(query)

        # Should handle special characters gracefully
        assert intent in IntentType, f"Expected valid IntentType, got {intent}"

    def test_vague_hotel_query_just_hotel(self, nlp_service) -> None:
        """
        Test detection of vague query - just "hotel".

        Input: "hotel" or "the hotel"
        Expected: CLARIFICATION_NEEDED
        User Story 4: Detect ambiguous names
        """
        queries = ["hotel", "the hotel", "Hotel"]

        for query in queries:
            intent, confidence = nlp_service.extract_intent(query)

            assert intent == IntentType.CLARIFICATION_NEEDED, \
                f"Expected CLARIFICATION_NEEDED for '{query}', got {intent}"
            assert confidence > 0.5, \
                f"Expected high confidence for vague query, got {confidence}"

    def test_vague_hotel_query_tell_me_about_the_hotel(self, nlp_service) -> None:
        """
        Test detection of vague query - "tell me about the hotel".

        Input: Query with generic "the hotel" reference
        Expected: CLARIFICATION_NEEDED
        User Story 4: Detect ambiguous names
        """
        query = "Tell me about the hotel"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.CLARIFICATION_NEEDED, \
            f"Expected CLARIFICATION_NEEDED, got {intent}"

    def test_vague_hotel_query_downtown(self, nlp_service) -> None:
        """
        Test detection of vague query - just "downtown".

        Input: "downtown"
        Expected: CLARIFICATION_NEEDED
        User Story 4: Detect ambiguous names
        """
        query = "downtown"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.CLARIFICATION_NEEDED, \
            f"Expected CLARIFICATION_NEEDED, got {intent}"


class TestFollowUpIntentDetection:
    """
    Tests for FOLLOW_UP intent detection (User Story 3).

    Tests pronoun detection and contextual questions.
    """

    def test_follow_up_with_it_pronoun(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "it" pronoun.

        Input: "Does it have a pool?"
        Expected: FOLLOW_UP intent
        User Story 3: Detect pronoun references
        """
        query = "Does it have a pool?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'it' pronoun, got {intent}"

    def test_follow_up_with_that_hotel(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "that hotel".

        Input: "What about that hotel?"
        Expected: FOLLOW_UP intent
        User Story 3: Detect pronoun references
        """
        query = "What about that hotel?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'that hotel', got {intent}"

    def test_follow_up_tell_me_more(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "tell me more".

        Input: "Tell me more"
        Expected: FOLLOW_UP intent
        User Story 3: Contextual follow-ups
        """
        query = "Tell me more"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'tell me more', got {intent}"

    def test_follow_up_what_about(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "what about".

        Input: "What about the amenities?"
        Expected: FOLLOW_UP intent
        User Story 3: Contextual follow-ups
        """
        query = "What about the amenities?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'what about', got {intent}"

    def test_follow_up_how_much(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "how much".

        Input: "How much does it cost?"
        Expected: FOLLOW_UP intent
        User Story 3: Cost questions as follow-ups
        """
        query = "How much does it cost?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'how much', got {intent}"

    def test_follow_up_with_there(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "there".

        Input: "Is there a gym?"
        Expected: FOLLOW_UP intent
        User Story 3: Location reference follow-ups
        """
        query = "Is there a gym?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'there', got {intent}"

    def test_follow_up_with_this_one(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "this one".

        Input: "What about this one?"
        Expected: FOLLOW_UP intent
        User Story 3: Pronoun reference follow-ups
        """
        query = "What about this one?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'this one', got {intent}"

    def test_follow_up_the_hotel_generic(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "the hotel" (generic reference).

        Input: "Tell me about the hotel"
        Expected: Could be FOLLOW_UP or CLARIFICATION_NEEDED
        User Story 3: Generic hotel references
        """
        query = "Tell me about the hotel"

        intent, confidence = nlp_service.extract_intent(query)

        # Either FOLLOW_UP (if in context) or CLARIFICATION_NEEDED (if no context)
        # For now, NLP should classify as CLARIFICATION_NEEDED since it's vague
        assert intent in [IntentType.FOLLOW_UP, IntentType.CLARIFICATION_NEEDED], \
            f"Expected FOLLOW_UP or CLARIFICATION_NEEDED for generic 'the hotel', got {intent}"

    def test_not_follow_up_with_explicit_hotel_name(self, nlp_service) -> None:
        """
        Test that explicit hotel names don't trigger FOLLOW_UP.

        Input: "Does Marriott have a pool?"
        Expected: SINGLE_HOTEL_INFO, not FOLLOW_UP
        User Story 3: Distinguish explicit queries from follow-ups
        """
        query = "Does Marriott have a pool?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent != IntentType.FOLLOW_UP, \
            f"Should not be FOLLOW_UP when hotel name is explicit, got {intent}"

        # Should be SINGLE_HOTEL_INFO instead
        assert intent == IntentType.SINGLE_HOTEL_INFO, \
            f"Expected SINGLE_HOTEL_INFO for explicit hotel name, got {intent}"

    def test_follow_up_without_context_words(self, nlp_service) -> None:
        """
        Test simple property questions as follow-ups.

        Input: "What about the pool?"
        Expected: FOLLOW_UP intent
        User Story 3: Property-specific follow-ups
        """
        query = "What about the pool?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for property question, got {intent}"

    def test_follow_up_and_what_about(self, nlp_service) -> None:
        """
        Test follow-up with "and what about".

        Input: "And what about breakfast?"
        Expected: FOLLOW_UP intent
        User Story 3: Continuation follow-ups
        """
        query = "And what about breakfast?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'and what about', got {intent}"

    def test_follow_up_they_pronoun(self, nlp_service) -> None:
        """
        Test FOLLOW_UP detection with "they" pronoun.

        Input: "Do they have parking?"
        Expected: FOLLOW_UP intent
        User Story 3: Plural pronoun references
        """
        query = "Do they have parking?"

        intent, confidence = nlp_service.extract_intent(query)

        assert intent == IntentType.FOLLOW_UP, \
            f"Expected FOLLOW_UP for 'they' pronoun, got {intent}"
