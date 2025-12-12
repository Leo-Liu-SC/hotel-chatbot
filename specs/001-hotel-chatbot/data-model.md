# Data Model: Hotel Information Chatbot

**Feature**: `001-hotel-chatbot`
**Date**: 2025-11-29
**Status**: Design Complete

## Overview

This document defines the core data entities, their relationships, and state transitions for the Hotel Information Chatbot system. All entities are defined at a logical level without implementation-specific details.

---

## Core Entities

### 1. Query

Represents a user's natural language question about hotels.

**Attributes**:
- `query_id`: Unique identifier (UUID)
- `session_id`: Reference to conversation session
- `text`: Raw user input string
- `timestamp`: When query was received
- `extracted_hotels`: List of hotel names identified in the query
- `intent_type`: Classification of query purpose
- `confidence_score`: Confidence in intent classification (0.0-1.0)

**Intent Types**:
- `SINGLE_HOTEL_INFO`: User asking about one specific hotel
- `HOTEL_COMPARISON`: User comparing multiple hotels
- `FOLLOW_UP`: Continuation of previous query (uses context)
- `CLARIFICATION_NEEDED`: Ambiguous query requiring user clarification
- `UNKNOWN`: Could not determine intent

**Validation Rules**:
- `text` must not be empty
- `text` length must be ≤ 500 characters
- `confidence_score` must be between 0.0 and 1.0
- `extracted_hotels` may be empty (for follow-up queries using context)

**Example**:
```json
{
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "text": "Compare Marriott Downtown and Hilton Garden Inn",
  "timestamp": "2025-11-29T10:15:30Z",
  "extracted_hotels": ["Marriott Downtown", "Hilton Garden Inn"],
  "intent_type": "HOTEL_COMPARISON",
  "confidence_score": 0.92
}
```

---

### 2. Hotel

Represents information about a specific hotel property.

**Attributes**:
- `hotel_id`: Unique identifier
- `name`: Official hotel name
- `location`: Structured address information
  - `address`: Street address
  - `city`: City name
  - `state_province`: State or province
  - `country`: Country name
  - `postal_code`: Postal/ZIP code
- `amenities`: List of available amenities
- `price_range`: Textual price indicator
- `rating`: Average user rating (0.0-5.0)
- `review_count`: Number of reviews
- `contact_info`: Contact details
  - `phone`: Phone number
  - `email`: Email address
  - `website`: Hotel website URL
- `data_source`: Origin of information
- `retrieved_at`: When data was fetched
- `cache_expires_at`: When cached data expires

**Validation Rules**:
- `name` is required and must not be empty
- `rating` must be between 0.0 and 5.0 if present
- `review_count` must be ≥ 0 if present
- `data_source` must be one of: `SKYSCANNER`, `GOOGLE_SEARCH`, `UNKNOWN`
- `cache_expires_at` must be ≤ 24 hours from `retrieved_at`

**Example**:
```json
{
  "hotel_id": "marriott-downtown-sf-001",
  "name": "Marriott Downtown San Francisco",
  "location": {
    "address": "55 Fourth Street",
    "city": "San Francisco",
    "state_province": "CA",
    "country": "USA",
    "postal_code": "94103"
  },
  "amenities": ["WiFi", "Pool", "Gym", "Restaurant", "Room Service"],
  "price_range": "$$$ (200-350 USD/night)",
  "rating": 4.2,
  "review_count": 1547,
  "contact_info": {
    "phone": "+1-415-896-1600",
    "email": "info@marriott-sf.com",
    "website": "https://marriott.com/sf-downtown"
  },
  "data_source": "SKYSCANNER",
  "retrieved_at": "2025-11-29T10:15:35Z",
  "cache_expires_at": "2025-11-30T10:15:35Z"
}
```

---

### 3. Conversation

Represents an ongoing dialogue session between user and chatbot.

**Attributes**:
- `session_id`: Unique session identifier (UUID)
- `created_at`: Session start timestamp
- `last_activity_at`: Last message timestamp
- `message_history`: Ordered list of messages
- `current_context`: Current conversation state
  - `last_mentioned_hotels`: Hotels discussed recently
  - `active_comparison`: Hotels being compared (if any)
  - `pending_clarification`: Clarification question awaiting answer
- `exchange_count`: Number of user-assistant exchanges
- `status`: Session status

**Session Status**:
- `ACTIVE`: Conversation in progress
- `IDLE`: No activity for >5 minutes
- `EXPIRED`: TTL reached, session closed
- `ERROR`: Unrecoverable error occurred

**State Transitions**:
```
ACTIVE → IDLE (after 5 min inactivity)
IDLE → ACTIVE (on new message)
IDLE → EXPIRED (after TTL reached)
ACTIVE → EXPIRED (after TTL reached)
ACTIVE → ERROR (on system failure)
ERROR → ACTIVE (on recovery/new session)
```

**Validation Rules**:
- `exchange_count` must be ≤ 20 (per spec constraint)
- `message_history` length must be ≤ 40 messages (20 exchanges)
- `last_activity_at` must be ≥ `created_at`
- Session auto-expires after 1 hour of inactivity

**Example**:
```json
{
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "created_at": "2025-11-29T10:00:00Z",
  "last_activity_at": "2025-11-29T10:15:45Z",
  "message_history": [
    {
      "role": "user",
      "content": "Tell me about Marriott Downtown",
      "timestamp": "2025-11-29T10:15:30Z"
    },
    {
      "role": "assistant",
      "content": "Marriott Downtown San Francisco is located at 55 Fourth Street...",
      "timestamp": "2025-11-29T10:15:35Z"
    }
  ],
  "current_context": {
    "last_mentioned_hotels": ["Marriott Downtown San Francisco"],
    "active_comparison": null,
    "pending_clarification": null
  },
  "exchange_count": 1,
  "status": "ACTIVE"
}
```

---

### 4. Response

Represents the chatbot's answer to a user query.

**Attributes**:
- `response_id`: Unique identifier
- `query_id`: Reference to original query
- `session_id`: Reference to conversation session
- `content`: Formatted response text (may include markdown)
- `hotels_included`: List of hotel references in response
- `data_sources`: Sources used to generate response
- `confidence_score`: Confidence in response accuracy (0.0-1.0)
- `generated_at`: Response generation timestamp
- `response_time_ms`: Time taken to generate (milliseconds)

**Data Source Entry**:
- `source_type`: `SKYSCANNER`, `GOOGLE_SEARCH`, `CACHED`
- `hotel_name`: Hotel this source applies to
- `retrieved_at`: When data was fetched
- `reliability_score`: Confidence in this source (0.0-1.0)

**Validation Rules**:
- `content` must not be empty
- `confidence_score` must be between 0.0 and 1.0
- `response_time_ms` must be > 0
- Must include at least one data source if hotels are referenced

**Example**:
```json
{
  "response_id": "resp-001",
  "query_id": "550e8400-e29b-41d4-a716-446655440000",
  "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "content": "**Marriott Downtown San Francisco** (⭐ 4.2/5.0)\n\n📍 55 Fourth Street, San Francisco, CA\n\n🏨 **Amenities**: WiFi, Pool, Gym, Restaurant, Room Service\n\n💵 **Price Range**: $$$ (200-350 USD/night)\n\n_Source: Skyscanner (retrieved 2 minutes ago)_",
  "hotels_included": ["marriott-downtown-sf-001"],
  "data_sources": [
    {
      "source_type": "SKYSCANNER",
      "hotel_name": "Marriott Downtown San Francisco",
      "retrieved_at": "2025-11-29T10:15:35Z",
      "reliability_score": 0.95
    }
  ],
  "confidence_score": 0.92,
  "generated_at": "2025-11-29T10:15:45Z",
  "response_time_ms": 4250
}
```

---

## Entity Relationships

```
┌─────────────┐       creates        ┌─────────────┐
│             │──────────────────────▶│             │
│ Conversation│                       │    Query    │
│             │◀──────────────────────│             │
└─────────────┘    references         └─────────────┘
       │                                      │
       │                                      │ generates
       │ contains                             │
       │                                      ▼
       │                              ┌─────────────┐
       │                              │             │
       │                              │  Response   │
       │                              │             │
       │                              └─────────────┘
       │                                      │
       │                                      │ includes
       │                                      │
       │                                      ▼
       │                              ┌─────────────┐
       └──────────────────────────────│             │
              references              │    Hotel    │
                                      │             │
                                      └─────────────┘
```

**Relationship Descriptions**:
- `Conversation` **creates** `Query`: Each user message creates a new query
- `Query` **references** `Conversation`: Queries belong to conversation session
- `Query` **generates** `Response`: Each query produces one response
- `Response` **includes** `Hotel`: Response may reference multiple hotels
- `Conversation` **references** `Hotel`: Context tracks recently discussed hotels

---

## State Transitions

### Conversation Flow

```
[User opens chatbot]
       ↓
[Create new Session] → ACTIVE
       ↓
[User sends message]
       ↓
[Create Query] → Extract Intent → Extract Hotels
       ↓
[Query Type?]
   ├─ SINGLE_HOTEL_INFO → Fetch hotel data → Generate response
   ├─ HOTEL_COMPARISON → Fetch multiple hotels → Compare → Generate response
   ├─ FOLLOW_UP → Use context hotels → Fetch data → Generate response
   ├─ CLARIFICATION_NEEDED → Generate clarification question → Wait for answer
   └─ UNKNOWN → Generate error message
       ↓
[Send Response] → Update conversation context
       ↓
[User responds or inactive?]
   ├─ Responds → Continue conversation (loop to "User sends message")
   ├─ Inactive 5 min → IDLE
   ├─ Inactive 60 min → EXPIRED
   └─ 20 exchanges → Warn user → Continue or EXPIRED
```

### Hotel Data Fetching

```
[Receive hotel query]
       ↓
[Check cache] → Found? → Return cached data
       ↓ Not found
[Try Skyscanner] → Success? → Cache → Return data
       ↓ Fail
[Try Google Search] → Success? → Cache → Return data
       ↓ Fail
[Return "Information unavailable" message]
```

---

## Data Storage Strategy

### Session Data (Redis)
- **Key Pattern**: `session:{session_id}`
- **Value**: JSON serialized Conversation entity
- **TTL**: 1 hour (3600 seconds)
- **Purpose**: Maintain conversation state across requests

### Cache Data (Redis)
- **Key Pattern**: `hotel_cache:{hotel_name_normalized}`
- **Value**: JSON serialized Hotel entity
- **TTL**: 24 hours (86400 seconds)
- **Purpose**: Reduce external API calls, improve response time

### Query Logs (Optional - PostgreSQL/SQLite)
- **Tables**: `queries`, `responses`
- **Purpose**: Analytics, debugging, improving NLP accuracy
- **Retention**: 90 days
- **PII**: No personally identifiable information stored

---

## Data Model Validation

### Mandatory Fields by Entity

| Entity | Mandatory Fields |
|--------|-----------------|
| **Query** | query_id, session_id, text, timestamp, intent_type |
| **Hotel** | hotel_id, name, data_source, retrieved_at |
| **Conversation** | session_id, created_at, last_activity_at, status |
| **Response** | response_id, query_id, session_id, content, generated_at |

### Business Rules

1. **Conversation Limits**:
   - Maximum 20 exchanges per session
   - Maximum 500 characters per user message
   - Session expires after 60 minutes of inactivity

2. **Hotel Comparison Limits**:
   - Maximum 3 hotels per comparison (per spec)
   - If >3 hotels requested, prompt user to narrow down

3. **Caching Strategy**:
   - Hotel data cached for 24 hours
   - Cache key normalized (lowercase, whitespace trimmed)
   - Source attribution maintained even for cached data

4. **Error Handling**:
   - If NLP confidence <0.6, request clarification
   - If all data sources fail, return graceful error message
   - If session expires, create new session transparently

---

## API Data Transfer Objects (DTOs)

These simplified structures are used for API communication (defined in OpenAPI spec):

**ChatMessageRequest**:
```typescript
{
  message: string,          // User's message
  session_id?: string       // Optional existing session ID
}
```

**ChatMessageResponse**:
```typescript
{
  response: string,         // Chatbot's formatted response
  session_id: string,       // Session ID for follow-ups
  hotels: HotelSummary[],   // Hotels referenced
  sources: string[]         // Data sources used
}
```

**HotelComparisonRequest**:
```typescript
{
  hotel_names: string[],    // 2-3 hotel names
  session_id?: string
}
```

---

**Data Model Design Complete** ✅
**Next**: Create API Contracts (OpenAPI specification)
