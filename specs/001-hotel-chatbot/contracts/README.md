# Hotel Chatbot API Contracts

**Feature**: `001-hotel-chatbot`
**Version**: 1.0.0
**Last Updated**: 2025-11-29

## Overview

This directory contains the OpenAPI 3.0 specification for the Hotel Information Chatbot REST API. The API enables natural language queries about hotel information, with data sourced from Skyscanner.net and internet search fallback.

### Key Capabilities

- **Natural Language Processing**: Extract hotel names and intent from user queries
- **Single Hotel Queries**: "Tell me about Marriott Downtown"
- **Multi-Hotel Comparison**: "Compare Marriott and Hilton" (up to 3 hotels)
- **Conversation Context**: Follow-up questions without repeating hotel names
- **Source Attribution**: Clear indication of data sources (Skyscanner vs. internet)
- **Session Management**: Maintain conversation state across requests

## Files

- **`chatbot-api.yaml`**: Complete OpenAPI 3.0 specification with all endpoints, schemas, and examples

## API Endpoints

### 1. POST /api/chat/message

Send a natural language message to the chatbot and receive a conversational response.

**Key Features**:
- Automatic intent classification
- Hotel name extraction
- Data retrieval from Skyscanner or internet
- Conversation context maintenance

**Request**:
```json
{
  "message": "Tell me about the Marriott Downtown San Francisco",
  "session_id": "optional-uuid-for-context"
}
```

**Response**:
```json
{
  "response": "**Marriott Downtown San Francisco** (⭐ 4.2/5.0)\n\n📍 55 Fourth Street...",
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "hotels": [
    {
      "hotel_id": "marriott-downtown-sf-001",
      "name": "Marriott Downtown San Francisco",
      "location": "55 Fourth Street, San Francisco, CA",
      "rating": 4.2,
      "price_range": "$$$ (200-350 USD/night)"
    }
  ],
  "sources": ["Skyscanner"]
}
```

### 2. GET /api/chat/session/{sessionId}

Retrieve complete conversation history for a session.

**Use Cases**:
- Resume conversation after page reload
- Review conversation history
- Debug context issues

**Response**:
```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2025-11-29T10:00:00Z",
  "last_activity_at": "2025-11-29T10:15:45Z",
  "status": "ACTIVE",
  "exchange_count": 3,
  "message_history": [
    {
      "role": "user",
      "content": "Tell me about Marriott Downtown",
      "timestamp": "2025-11-29T10:15:30Z"
    },
    {
      "role": "assistant",
      "content": "**Marriott Downtown San Francisco** is located at...",
      "timestamp": "2025-11-29T10:15:35Z"
    }
  ],
  "current_context": {
    "last_mentioned_hotels": ["Marriott Downtown San Francisco"],
    "active_comparison": null,
    "pending_clarification": null
  }
}
```

### 3. POST /api/chat/compare

Compare 2-3 hotels side-by-side with structured output.

**Request**:
```json
{
  "hotel_names": [
    "Marriott Downtown San Francisco",
    "Hilton Garden Inn San Francisco"
  ],
  "session_id": "optional-uuid-for-context"
}
```

**Response**:
```json
{
  "comparison_table": "| Feature | Marriott Downtown | Hilton Garden Inn |\n|---------|-------------------|-------------------|\n| Rating | ⭐ 4.2/5.0 | ⭐ 4.0/5.0 |",
  "hotels": [
    {
      "hotel_id": "marriott-downtown-sf-001",
      "name": "Marriott Downtown San Francisco",
      "rating": 4.2,
      "price_range": "$$$ (200-350 USD/night)",
      "amenities": ["WiFi", "Pool", "Gym", "Restaurant"]
    },
    {
      "hotel_id": "hilton-garden-sf-002",
      "name": "Hilton Garden Inn San Francisco",
      "rating": 4.0,
      "price_range": "$$ (150-250 USD/night)",
      "amenities": ["WiFi", "Gym", "Business Center"]
    }
  ],
  "sources": ["Skyscanner", "Google Search"],
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
```

### 4. GET /api/health

Health check endpoint for monitoring and deployment verification.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-29T10:30:00Z",
  "version": "1.0.0",
  "services": {
    "nlp": "operational",
    "redis": "operational",
    "skyscanner": "operational",
    "search": "operational"
  }
}
```

## Error Handling

All errors follow a consistent format with machine-readable error codes:

```json
{
  "error": "Human-readable error message",
  "error_code": "MACHINE_READABLE_CODE",
  "details": "Additional context (optional)",
  "retry_after": 60
}
```

### Error Codes

| Code | HTTP Status | Description |
|------|-------------|-------------|
| `INVALID_INPUT` | 400 | Request validation failed |
| `MESSAGE_TOO_LONG` | 400 | Message exceeds 500 character limit |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests (10/minute default) |
| `SESSION_NOT_FOUND` | 404 | Session expired or doesn't exist |
| `HOTEL_NOT_FOUND` | 404 | One or more hotels not found |
| `INVALID_COMPARISON_COUNT` | 400 | Must compare 2-3 hotels |
| `INTERNAL_ERROR` | 500 | Unexpected server error |
| `SERVICE_UNAVAILABLE` | 503 | Temporary service outage |

## Using the Contract

### For Frontend Developers

1. **View the OpenAPI Spec**: Open `chatbot-api.yaml` in [Swagger Editor](https://editor.swagger.io/) for interactive documentation

2. **Generate TypeScript Types**:
   ```bash
   npx openapi-typescript contracts/chatbot-api.yaml --output src/types/api.ts
   ```

3. **Mock API Responses**: Use examples from the spec to create mock data for parallel development:
   ```typescript
   // src/mocks/chatApi.ts
   import { ChatMessageResponse } from '../types/api';

   export const mockChatResponse: ChatMessageResponse = {
     response: "**Marriott Downtown San Francisco** (⭐ 4.2/5.0)...",
     session_id: "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
     hotels: [/* ... */],
     sources: ["Skyscanner"]
   };
   ```

4. **API Client Implementation**:
   ```typescript
   // src/services/chatApi.ts
   import axios from 'axios';
   import { ChatMessageRequest, ChatMessageResponse } from '../types/api';

   const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

   export async function sendMessage(
     request: ChatMessageRequest
   ): Promise<ChatMessageResponse> {
     const response = await axios.post(
       `${API_BASE_URL}/api/chat/message`,
       request
     );
     return response.data;
   }
   ```

### For Backend Developers

1. **Generate Python Models** (optional):
   ```bash
   datamodel-codegen --input contracts/chatbot-api.yaml \
     --output src/models/api_models.py \
     --input-file-type openapi
   ```

2. **Implement Endpoints**: Use FastAPI with OpenAPI validation:
   ```python
   from fastapi import FastAPI
   from pydantic import BaseModel

   class ChatMessageRequest(BaseModel):
       message: str
       session_id: str | None = None

   @app.post("/api/chat/message")
   async def send_message(request: ChatMessageRequest):
       # Implementation here
       pass
   ```

3. **Validate Against Contract**: Run contract tests to ensure compliance

### For QA/Testing

1. **Manual API Testing**: Use Postman or curl with examples from the spec:
   ```bash
   curl -X POST http://localhost:8000/api/chat/message \
     -H "Content-Type: application/json" \
     -d '{"message": "Tell me about Marriott Downtown"}'
   ```

2. **Contract Testing**: Verify API implementation matches specification:
   ```python
   # tests/contract/test_chat_api_contract.py
   import pytest
   from pydantic import ValidationError

   def test_chat_message_response_schema(client):
       response = client.post("/api/chat/message", json={
           "message": "Tell me about Marriott Downtown"
       })
       assert response.status_code == 200
       # Validate response matches ChatMessageResponse schema
       data = response.json()
       assert "response" in data
       assert "session_id" in data
       assert "hotels" in data
       assert "sources" in data
   ```

## Contract Testing Strategy

Contract tests ensure the backend implementation matches this specification:

### Backend Contract Tests

Located in `backend/tests/contract/`:

1. **Schema Validation**: Verify all responses match OpenAPI schemas
2. **Example Validation**: Test that documented examples work correctly
3. **Error Response Format**: Ensure all errors follow standard format
4. **HTTP Status Codes**: Validate correct status codes for all scenarios

### Frontend Contract Tests

Located in `frontend/tests/contract/`:

1. **Type Safety**: Verify TypeScript types match API responses
2. **Mock Data Validity**: Ensure mock data conforms to schemas
3. **API Client Tests**: Test API client handles all response types

### Running Contract Tests

```bash
# Backend
cd backend
pytest tests/contract/ -v

# Frontend
cd frontend
npm run test:contract
```

## Versioning

This API follows semantic versioning (SemVer):

- **Major version** (1.x.x): Breaking changes to request/response schemas
- **Minor version** (x.1.x): New endpoints or optional fields added
- **Patch version** (x.x.1): Bug fixes, documentation updates

**Current Version**: 1.0.0 (Initial release)

## Validation Tools

### Validate OpenAPI Spec

```bash
# Using openapi-spec-validator
pip install openapi-spec-validator
openapi-spec-validator contracts/chatbot-api.yaml

# Using Swagger CLI
npm install -g @apidevtools/swagger-cli
swagger-cli validate contracts/chatbot-api.yaml
```

### Generate Documentation

```bash
# Generate static HTML docs
npx redoc-cli bundle contracts/chatbot-api.yaml -o docs/api.html

# Serve interactive docs
npx @redocly/cli preview-docs contracts/chatbot-api.yaml
```

## Development Workflow

1. **Design Phase** (Current):
   - ✅ Create OpenAPI specification
   - ✅ Review and approve API contracts
   - ⏳ Generate types/models for frontend and backend

2. **Implementation Phase**:
   - Backend: Implement endpoints with contract validation
   - Frontend: Build UI with mocked API responses
   - Parallel development enabled by clear contract

3. **Integration Phase**:
   - Run contract tests to verify compliance
   - Replace mocks with real API calls
   - End-to-end testing

4. **Deployment Phase**:
   - Health check endpoint for monitoring
   - API versioning for backward compatibility

## Assumptions & Constraints

From the specification and data model:

- **Rate Limiting**: 10 requests/minute per IP (configurable)
- **Message Length**: Maximum 500 characters
- **Session Duration**: 1 hour TTL (auto-expires)
- **Max Exchanges**: 20 user-assistant exchanges per session
- **Comparison Limit**: 2-3 hotels maximum
- **Cache Duration**: 24 hours for hotel data
- **Response Time**: <5 seconds for 90% of queries (success criterion)

## Support & Questions

For questions about the API contract:

1. Review examples in `chatbot-api.yaml`
2. Check data model: `../data-model.md`
3. Consult feature spec: `../spec.md`
4. Contact: API team

## Related Documentation

- [Feature Specification](../spec.md) - WHAT we're building (user stories, requirements)
- [Implementation Plan](../plan.md) - HOW we're building it (architecture, tech stack)
- [Data Model](../data-model.md) - Core entities and relationships
- [Research Decisions](../research.md) - Technical choices and rationale

---

**Contract Version**: 1.0.0
**Created**: 2025-11-29
**Status**: ✅ Ready for implementation
