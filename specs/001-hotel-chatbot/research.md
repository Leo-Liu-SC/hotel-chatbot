# Research & Technical Decisions: Hotel Information Chatbot

**Feature**: `001-hotel-chatbot`
**Date**: 2025-11-29
**Status**: ✅ Complete

## Overview

This document captures technical research and decisions made during Phase 0 to resolve unknowns identified in the implementation plan. Each decision includes rationale, alternatives considered, and implementation guidance.

---

## 1. NLP Library Selection

### Decision: **spaCy with custom intent classification**

### Rationale:
- **spaCy** provides fast, production-ready NLP with excellent entity recognition
- Lower latency (<500ms requirement) compared to transformer models
- Smaller memory footprint (~200MB) vs transformers (~1-2GB)
- Built-in entity recognition perfect for extracting hotel names
- Can be extended with custom intent classifiers if needed
- Well-documented, mature library with good FastAPI integration

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **Transformers (BERT/GPT)** | State-of-art accuracy, handles complex queries | High latency (>1s), large memory (>1GB), overkill for MVP | Exceeds performance budget for MVP; accuracy not critical initially |
| **Rasa** | Complete conversational AI framework | Heavy framework, long training time, steep learning curve | Too complex for simple intent extraction; longer dev time |
| **Regex/Keywords** | Fastest, simplest | Poor accuracy, brittle, no learning capability | Doesn't meet 85% accuracy success criterion |

### Implementation Approach:
1. Use spaCy's pre-trained `en_core_web_sm` model for entity recognition
2. Build simple intent classifier using pattern matching for MVP:
   - Single hotel query: "tell me about [HOTEL]", "what is [HOTEL]"
   - Comparison: "compare [HOTEL] and [HOTEL]"
   - Follow-up: pronouns ("it", "that hotel") with no hotel mention
3. Extract hotel names using spaCy's Named Entity Recognition (NER)
4. Future enhancement: Train custom intent classifier if accuracy <85%

**Libraries**: `spacy==3.7+`, `en_core_web_sm` model

---

## 2. Skyscanner Integration Method

### Decision: **Web scraping with HTML parsing (no official API available)**

### Rationale:
- Skyscanner does not offer a public API for hotel information
- Their previous partner API was discontinued in 2023
- Web scraping is the only viable option for accessing Skyscanner data
- Must implement respectful scraping: rate limiting, caching, user agent
- Legal risk: Check Skyscanner ToS, but public data scraping generally acceptable

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **Official API** | Reliable, legal, structured data | Does not exist publicly | Not available |
| **RapidAPI Skyscanner** | API-like interface | Requires paid subscription, limited hotel data | Cost prohibitive for MVP; hotel coverage unclear |
| **Direct Skyscanner partnership** | Official, reliable | Months-long approval process, business requirements | Not feasible for MVP timeline |

### Implementation Approach:
1. **Tool**: Use `httpx` for HTTP requests + `BeautifulSoup4` for HTML parsing
2. **Caching**: Cache Skyscanner results for 24 hours (per spec assumption)
3. **Rate Limiting**: Max 1 request per 2 seconds to Skyscanner to avoid blocking
4. **User Agent**: Set realistic browser user agent
5. **Fallback**: Circuit breaker pattern - if Skyscanner fails 3 times, skip to search
6. **URL Pattern**:
   ```
   https://www.skyscanner.net/hotels/[location]/[hotel-name]
   ```
7. **Extracted Data**: Hotel name, location, amenities list, rating, price range

**Libraries**: `httpx==0.25+`, `beautifulsoup4==4.12+`

**Legal Consideration**: Implement `robots.txt` check and respect rate limits

---

## 3. Internet Search Implementation

### Decision: **Google Custom Search API (free tier)**

### Rationale:
- Google Custom Search JSON API provides 100 free queries/day
- Structured JSON responses easy to parse
- Reliable, high-quality results
- Simple REST API integration
- Can upgrade to paid tier ($5/1000 queries) if needed
- Official API means no scraping concerns

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **Web Scraping Google** | Free, unlimited | Violates ToS, IP blocking risk, unreliable | Legal and reliability issues |
| **Bing Search API** | Good free tier (1000 queries/month) | Requires Azure account, slightly lower quality | Google more familiar, better docs |
| **SerpAPI** | No API key limits, reliable | Costs $50/month minimum | Too expensive for MVP |
| **DuckDuckGo API** | Completely free, privacy-focused | Less comprehensive results, no official API | Lower result quality |

### Implementation Approach:
1. Use Google Custom Search JSON API with free API key
2. Configure custom search engine to prioritize hotel/travel sites
3. Query format: `"[Hotel Name]" hotel [location] amenities reviews`
4. Parse top 5 results, extract relevant hotel information
5. Cache search results for 24 hours
6. Fallback: If quota exceeded, return "Information temporarily unavailable"

**API**: Google Custom Search JSON API
**Endpoint**: `https://www.googleapis.com/customsearch/v1`
**Rate Limit**: 100 queries/day (free tier)
**Libraries**: `httpx` (already included)

**Configuration**: Requires `GOOGLE_SEARCH_API_KEY` and `GOOGLE_SEARCH_ENGINE_ID` environment variables

---

## 4. Conversation State Management

### Decision: **Redis with session-based storage**

### Rationale:
- Fast in-memory storage (sub-millisecond access)
- Built-in TTL (time-to-live) for automatic session cleanup
- Supports horizontal scaling (multiple backend instances)
- Persistence optional (can enable RDB snapshots if needed)
- Simple key-value structure sufficient for conversation context
- Low operational overhead with Docker deployment

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **In-Memory (dict)** | Simplest, fastest | Lost on restart, can't scale horizontally | Doesn't support multi-instance deployment |
| **PostgreSQL** | Full persistence, ACID | Slower than Redis, overkill for temp sessions | Performance overhead for ephemeral data |
| **SQLite** | Simple, file-based | Single-process, no horizontal scaling | Can't scale beyond single instance |

### Implementation Approach:
1. Use Redis with 1-hour TTL for session keys
2. Store conversation state as JSON under key: `session:{session_id}`
3. State structure:
   ```json
   {
     "session_id": "uuid",
     "messages": [{"role": "user|assistant", "content": "..."}],
     "current_hotel": "hotel name or null",
     "created_at": "timestamp",
     "last_activity": "timestamp"
   }
   ```
4. Session cleanup: Redis auto-expires after 1 hour of inactivity
5. Connection pooling via `redis-py` with async support

**Libraries**: `redis==5.0+` (with asyncio support)
**Configuration**: `REDIS_URL` environment variable (default: `redis://localhost:6379`)

---

## 5. Web Scraping Best Practices

### Decision: **BeautifulSoup4 for static content, Playwright for JavaScript-heavy pages**

### Rationale:
- Most hotel info pages are static HTML or lightly dynamic
- BeautifulSoup4 is lightweight and sufficient for 90% of cases
- Playwright available as fallback for JavaScript-rendered content
- Two-tier approach balances performance and capability

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **Scrapy** | Full framework, fast | Overkill for simple scraping, learning curve | Too complex for MVP needs |
| **Playwright only** | Handles all content types | Slow (~3-5s per page), high memory | Exceeds performance budget for most cases |
| **Selenium** | Mature, well-known | Slower than Playwright, older architecture | Playwright is faster, more modern |

### Implementation Approach:
1. **Default**: Use `httpx` + `BeautifulSoup4` for static HTML
2. **Fallback**: If critical data missing, retry with Playwright
3. **Detection**: Check for "loading" indicators or empty content to trigger Playwright
4. **Performance**:
   - BeautifulSoup: ~200-500ms per page
   - Playwright: ~3-5s per page (only when needed)

**Libraries**:
- Primary: `httpx + beautifulsoup4` (already decided)
- Fallback: `playwright==1.40+` (optional, install only if needed)

**Best Practices**:
- Respectful rate limiting (2s between requests)
- Rotate user agents
- Check `robots.txt` before scraping
- Handle 429 (Too Many Requests) with exponential backoff
- Cache aggressively (24-hour TTL)

---

## 6. Frontend State Management

### Decision: **React Context API with custom hooks**

### Rationale:
- Sufficient for chat application scope (single conversation state)
- No external dependencies needed (built into React)
- Simpler than Redux, less boilerplate
- Easy to understand and maintain
- Can upgrade to Zustand later if complexity grows

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **Redux** | Industry standard, dev tools, middleware | Heavy boilerplate, learning curve, overkill | Excessive complexity for single chat state |
| **Zustand** | Lightweight, simple API, good dev tools | External dependency | Context API sufficient for MVP |
| **Jotai/Recoil** | Atomic state, great performance | Newer, less mature, learning curve | Not worth complexity for MVP |

### Implementation Approach:
1. Create `ChatContext` for conversation state
2. Custom hooks:
   - `useChat()`: Access chat messages, send message
   - `useHotelQuery()`: Execute hotel queries
3. State structure:
   ```typescript
   {
     messages: Message[],
     isLoading: boolean,
     currentHotels: Hotel[],
     error: string | null
   }
   ```
4. Context provider wraps main `ChatPage` component
5. API calls in custom hooks using Axios

**Libraries**: None (React built-in Context API)

---

## 7. Rate Limiting & Anti-Abuse

### Decision: **slowapi (FastAPI rate limiting middleware)**

### Rationale:
- FastAPI-native rate limiting library
- IP-based limiting out of the box
- Configurable limits per endpoint
- Redis-backed for distributed limiting across instances
- Simple decorator syntax

### Alternatives Considered:
| Alternative | Pros | Cons | Why Rejected |
|------------|------|------|--------------|
| **fastapi-limiter** | Good FastAPI integration | Less actively maintained | slowapi more popular, better docs |
| **Custom middleware** | Full control | More dev time, need to handle edge cases | Not worth reinventing wheel |
| **nginx rate limiting** | Offload from app | Requires nginx, less flexible | Want application-level control |

### Implementation Approach:
1. Install `slowapi` with Redis backend
2. Configure limits:
   - Default: 10 requests/minute per IP
   - Health endpoint: No limit
   - Compare endpoint: 5 requests/minute (more expensive operation)
3. Response on limit exceeded:
   ```json
   {
     "error": "Too many requests. Please wait before trying again.",
     "retry_after": 60
   }
   ```
4. Use Redis for shared rate limit state across backend instances

**Libraries**: `slowapi==0.1.9+`
**Configuration**: `RATE_LIMIT_REDIS_URL` (shares same Redis as sessions)

---

## Technology Stack Summary

### Backend (Python 3.11+)
- **Framework**: FastAPI 0.104+
- **NLP**: spaCy 3.7+ with `en_core_web_sm` model
- **HTTP Client**: httpx 0.25+
- **HTML Parsing**: BeautifulSoup4 4.12+
- **Session Storage**: redis 5.0+
- **Rate Limiting**: slowapi 0.1.9+
- **Testing**: pytest 7.4+, pytest-mock 3.12+

### Frontend (TypeScript 5+)
- **Framework**: React 18.2+
- **Routing**: React Router 7
- **HTTP Client**: Axios 1.6+
- **Build Tool**: Vite 5.0+
- **Testing**: Vitest 1.0+, React Testing Library 14.1+
- **State Management**: React Context API (built-in)

### Infrastructure
- **Session Store**: Redis 7.2+
- **Containerization**: Docker
- **Search API**: Google Custom Search JSON API

---

## Implementation Priorities

### Phase 1 (MVP - Core Functionality):
1. ✅ Basic NLP with spaCy (single hotel queries)
2. ✅ Skyscanner web scraping
3. ✅ Google Search fallback
4. ✅ Redis session management
5. ✅ Rate limiting with slowapi

### Phase 2 (Enhancement):
1. Improve NLP accuracy with custom training
2. Add Playwright fallback for JavaScript pages
3. Expand search sources beyond Google
4. Add conversation analytics
5. Implement A/B testing for response formatting

---

## Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|---------|------------|
| Skyscanner blocking | Medium | High | Respect rate limits, use caching, implement circuit breaker |
| NLP accuracy <85% | Medium | Medium | Start simple, iterate based on user feedback, add custom training |
| Google Search quota exceeded | Low | Medium | Monitor usage, implement quota alerts, have backup search options |
| Redis downtime | Low | High | Enable Redis persistence, implement graceful degradation to in-memory |
| Web scraping fragility | High | Medium | Version HTML selectors, log failures, quick fallback to search |

---

## Next Steps

1. ✅ **Phase 0 Complete**: All technical decisions finalized
2. **Phase 1**: Create data models, API contracts, and quickstart guide
3. **Phase 2**: Break down into development tasks with `/speckit.tasks`
4. **Implementation**: Begin TDD cycle following constitution guidelines

---

## Appendix: Environment Variables

```bash
# Backend Configuration
PYTHON_ENV=development|production
REDIS_URL=redis://localhost:6379/0
RATE_LIMIT_REDIS_URL=${REDIS_URL}

# Search & Scraping
GOOGLE_SEARCH_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_engine_id_here
SKYSCANNER_CACHE_TTL=86400  # 24 hours in seconds

# Application Settings
SESSION_TTL=3600  # 1 hour in seconds
MAX_CONVERSATION_EXCHANGES=20
HOTEL_COMPARISON_LIMIT=3
DEFAULT_RATE_LIMIT=10/minute

# Frontend (build-time)
VITE_API_BASE_URL=http://localhost:8000
```

---

**Research Phase Complete** ✅
**Ready for Phase 1**: Data Model & API Contract Design
