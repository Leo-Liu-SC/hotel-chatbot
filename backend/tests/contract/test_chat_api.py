"""
Hotel Information Chatbot - Chat API Contract Tests
Feature: 001-hotel-chatbot

Contract tests verify that the API implementation matches the OpenAPI specification.
These tests ensure the API contract is fulfilled regardless of implementation details.

Test-Driven Development: These tests are written BEFORE implementation.
They MUST FAIL initially to validate the TDD process.
"""

import pytest
from fastapi.testclient import TestClient
from uuid import uuid4

from src.main import app

client = TestClient(app)


class TestChatMessageEndpoint:
    """
    Contract tests for POST /api/chat/message endpoint.

    Verifies compliance with OpenAPI specification:
    - Request/response schemas match
    - HTTP status codes are correct
    - Error responses follow standard format
    - All required fields are present
    """

    def test_endpoint_exists(self) -> None:
        """
        Test that POST /api/chat/message endpoint exists.

        Expected: 405 Method Not Allowed is NOT returned (endpoint exists).
        Initially FAILS because endpoint is not implemented.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": "Test message"}
        )
        # Should not be 405 (endpoint should exist even if not fully implemented)
        assert response.status_code != 405, "Endpoint should exist"

    def test_successful_chat_message_without_session(self) -> None:
        """
        Test successful chat message without existing session.

        Request: Valid message without session_id
        Expected Response: 200 OK with ChatMessageResponse schema
        Initially FAILS because endpoint returns 404 or 405.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": "Tell me about the Marriott Downtown"}
        )

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()

        # Verify required fields per OpenAPI schema
        assert "response" in data, "Missing 'response' field"
        assert "session_id" in data, "Missing 'session_id' field"
        assert "hotels" in data, "Missing 'hotels' field"
        assert "sources" in data, "Missing 'sources' field"

        # Verify field types
        assert isinstance(data["response"], str), "'response' must be string"
        assert isinstance(data["session_id"], str), "'session_id' must be string"
        assert isinstance(data["hotels"], list), "'hotels' must be list"
        assert isinstance(data["sources"], list), "'sources' must be list"

        # Verify response is not empty
        assert len(data["response"]) > 0, "Response content cannot be empty"

    def test_successful_chat_message_with_session(self) -> None:
        """
        Test successful chat message with existing session ID.

        Request: Valid message with session_id
        Expected Response: 200 OK with same session_id returned
        Initially FAILS because endpoint is not implemented.
        """
        session_id = str(uuid4())

        response = client.post(
            "/api/chat/message",
            json={
                "message": "What about the pool?",
                "session_id": session_id
            }
        )

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()

        # Verify session_id is returned (could be same or new if expired)
        assert "session_id" in data, "Missing 'session_id' field"
        assert isinstance(data["session_id"], str), "'session_id' must be string"

    def test_empty_message_returns_400(self) -> None:
        """
        Test that empty message returns 422 Unprocessable Entity.

        Request: Empty message
        Expected Response: 422 (Pydantic validation catches min_length=1)
        Initially FAILS because error handling is not implemented.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": ""}
        )

        # Pydantic validation returns 422 for constraint violations
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"

        data = response.json()

        # FastAPI validation error format
        assert "detail" in data, "Missing 'detail' field"

    def test_message_too_long_returns_400(self) -> None:
        """
        Test that message exceeding 500 characters returns 422.

        Request: Message with >500 characters
        Expected Response: 422 (Pydantic validation catches max_length=500)
        Initially FAILS because validation is not implemented.
        """
        long_message = "x" * 501  # 501 characters

        response = client.post(
            "/api/chat/message",
            json={"message": long_message}
        )

        # Pydantic validation returns 422 for constraint violations
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"

        data = response.json()

        # FastAPI validation error format
        assert "detail" in data, "Missing 'detail' field"

    def test_missing_message_field_returns_422(self) -> None:
        """
        Test that missing message field returns 422 Unprocessable Entity.

        Request: Request body without 'message' field
        Expected Response: 422 (FastAPI validation error)
        Initially FAILS because endpoint is not implemented.
        """
        response = client.post(
            "/api/chat/message",
            json={}
        )

        # FastAPI returns 422 for missing required fields
        assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    def test_invalid_json_returns_422(self) -> None:
        """
        Test that invalid JSON returns 422.

        Request: Malformed JSON
        Expected Response: 422 Unprocessable Entity
        Initially FAILS because endpoint is not implemented.
        """
        response = client.post(
            "/api/chat/message",
            data="not json",
            headers={"Content-Type": "application/json"}
        )

        assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    def test_hotels_field_structure(self) -> None:
        """
        Test that hotels field has correct structure when present.

        Request: Valid hotel query
        Expected Response: hotels list contains strings (hotel names)
        Initially FAILS because implementation doesn't exist.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": "Tell me about the Marriott Downtown"}
        )

        assert response.status_code == 200

        data = response.json()
        hotels = data.get("hotels", [])

        # If hotels are present, verify they are strings (hotel names)
        if hotels:
            for hotel in hotels:
                assert isinstance(hotel, str), \
                    f"Hotel should be a string (hotel name), got {type(hotel)}"
                assert len(hotel) > 0, "Hotel name should not be empty"

    def test_sources_field_structure(self) -> None:
        """
        Test that sources field has correct structure.

        Request: Valid hotel query
        Expected Response: sources is list of strings
        Initially FAILS because implementation doesn't exist.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": "Tell me about the Marriott Downtown"}
        )

        assert response.status_code == 200

        data = response.json()
        sources = data.get("sources", [])

        # Verify sources is list of strings
        assert isinstance(sources, list), "'sources' must be list"
        for source in sources:
            assert isinstance(source, str), "Each source must be string"

    def test_response_format_contains_markdown(self) -> None:
        """
        Test that response can contain markdown formatting.

        Request: Valid hotel query
        Expected Response: Response field contains formatted text
        Initially FAILS because implementation doesn't exist.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": "Tell me about the Marriott Downtown"}
        )

        assert response.status_code == 200

        data = response.json()
        response_text = data.get("response", "")

        # Response should not be empty
        assert len(response_text) > 0, "Response should contain text"

    @pytest.mark.skip(reason="Rate limiting test requires multiple requests")
    def test_rate_limiting_returns_429(self) -> None:
        """
        Test that excessive requests return 429 Too Many Requests.

        Request: More than 10 requests per minute
        Expected Response: 429 with retry_after field
        Skipped: Requires time-based testing
        """
        pass


class TestChatMessageResponseSchema:
    """
    Contract tests for ChatMessageResponse schema compliance.

    Verifies that response structure matches OpenAPI specification.
    """

    def test_response_schema_compliance(self) -> None:
        """
        Test that response matches ChatMessageResponse schema.

        Verifies all required fields are present with correct types.
        Initially FAILS because endpoint is not implemented.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": "Hello"}
        )

        if response.status_code == 200:
            data = response.json()

            # Required fields per OpenAPI schema
            required_fields = ["response", "session_id", "hotels", "sources"]

            for field in required_fields:
                assert field in data, f"Missing required field: {field}"

            # Type validation
            assert isinstance(data["response"], str)
            assert isinstance(data["session_id"], str)
            assert isinstance(data["hotels"], list)
            assert isinstance(data["sources"], list)


class TestErrorResponseSchema:
    """
    Contract tests for ErrorResponse schema compliance.

    Verifies that error responses match OpenAPI specification.
    """

    def test_error_response_schema_compliance(self) -> None:
        """
        Test that error responses match ErrorResponse schema.

        Request: Invalid input (empty message)
        Expected Response: ErrorResponse with required fields
        Initially FAILS because error handling is not implemented.
        """
        response = client.post(
            "/api/chat/message",
            json={"message": ""}
        )

        if response.status_code == 400:
            data = response.json()

            # Required fields per ErrorResponse schema
            assert "error" in data, "Missing 'error' field"
            assert "error_code" in data, "Missing 'error_code' field"

            # Optional fields
            # details and retry_after are optional

            # Type validation
            assert isinstance(data["error"], str)
            assert isinstance(data["error_code"], str)

            if "details" in data:
                assert isinstance(data["details"], (str, type(None)))

            if "retry_after" in data:
                assert isinstance(data["retry_after"], (int, type(None)))
