# Implementation Plan: Hotel Information Chatbot

**Branch**: `001-hotel-chatbot` | **Date**: 2025-11-29 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-hotel-chatbot/spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build a conversational chatbot that answers natural language questions about hotels by retrieving information from Skyscanner.net as the primary source, with automatic fallback to internet search. The system must support single hotel queries, multi-hotel comparisons (up to 3), and maintain conversation context for follow-up questions. The chatbot provides a React-based frontend interface with a Python backend handling NLP, data retrieval, and conversation management.

## Technical Context

**Language/Version**:
- Frontend: TypeScript 5+ (React 18+)
- Backend: Python 3.11+

**Primary Dependencies**:
- Frontend: React 18, React Router 7, Axios, Vite
- Backend: FastAPI, httpx (for Skyscanner/web requests), spaCy or transformers (NLP), BeautifulSoup4/scrapy (web scraping)

**Storage**:
- Session-based conversation state (Redis for session management)
- Optional: SQLite/PostgreSQL for query logging and analytics (non-PII)

**Testing**:
- Frontend: Vitest + React Testing Library
- Backend: pytest + pytest-mock
- Contract tests for API endpoints
- Integration tests for Skyscanner/search fallback

**Target Platform**: Web application (browser-based frontend, containerized backend services)

**Project Type**: Web application (frontend + backend)

**Performance Goals**:
- 90% of queries return results within 5 seconds
- Support 100 concurrent users initially (scalable to 1000+)
- NLP intent extraction < 500ms
- Data retrieval from sources < 4 seconds

**Constraints**:
- Response time: <5 seconds for 90% of queries
- Memory: Backend service < 512MB per instance
- Conversation context: Max 20 exchanges per session
- Rate limiting: 10 requests/minute per IP to prevent abuse

**Scale/Scope**:
- Initial MVP: 100-500 daily active users
- Conversation sessions: Up to 10,000 per day
- Hotel database: No local storage, all queries are real-time
- Supported hotel count: Unlimited (dependent on Skyscanner and search coverage)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Test-First Development (NON-NEGOTIABLE)
- ✅ **PASS**: Plan includes comprehensive testing strategy
- Test cases will be written for all user stories before implementation
- Coverage target: 80% minimum for both frontend and backend
- TDD workflow will be enforced in development tasks

### API-First Design
- ✅ **PASS**: Phase 1 includes OpenAPI contract generation
- API contracts will be defined before backend implementation
- Frontend will mock API responses during parallel development
- Contract tests will verify API compliance

### Technology Stack Standards
- ✅ **PASS**: Aligns with constitution
  - **Frontend**: React 18+ ✓, React Router 7 ✓, TypeScript ✓
  - **Backend**: Python 3.11+ for NLP and data processing ✓
  - Rationale: Python chosen for strong NLP libraries (spaCy, transformers) and web scraping capabilities

### Component Architecture
- ✅ **PASS**: Clean architecture planned
  - **Frontend**: Atomic design (Chat components, Hotel cards, Comparison tables)
  - **Backend**: Controllers (API endpoints) → Services (business logic) → Repositories (data access)
  - Dependency injection for testability

### Code Quality & Observability
- ✅ **PASS**: Quality gates and observability planned
  - Linting: ESLint/Prettier (frontend), Black/Pylint (backend)
  - Logging: Structured JSON logs with correlation IDs
  - Monitoring: Health check endpoints, request tracing
  - Error handling: User-friendly messages, detailed backend logs

**Gate Status**: ✅ **ALL GATES PASSED** - Proceed to Phase 0

## Project Structure

### Documentation (this feature)

```text
specs/001-hotel-chatbot/
├── plan.md              # This file (/speckit.plan command output)
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   ├── chatbot-api.yaml # OpenAPI 3.0 specification
│   └── README.md        # Contract documentation
└── tasks.md             # Phase 2 output (/speckit.tasks command)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── api/                      # FastAPI endpoints
│   │   ├── routes/
│   │   │   ├── chat.py          # Chat message endpoints
│   │   │   ├── hotels.py        # Hotel info endpoints
│   │   │   └── health.py        # Health check
│   │   └── middleware/
│   │       ├── cors.py
│   │       └── rate_limit.py
│   ├── services/                 # Business logic layer
│   │   ├── nlp_service.py       # Intent extraction, entity recognition
│   │   ├── hotel_service.py     # Hotel data orchestration
│   │   ├── skyscanner_service.py # Skyscanner integration
│   │   ├── search_service.py    # Internet search fallback
│   │   └── conversation_service.py # Context management
│   ├── models/                   # Data models
│   │   ├── query.py
│   │   ├── hotel.py
│   │   ├── conversation.py
│   │   └── response.py
│   ├── repositories/             # Data access layer
│   │   ├── session_repository.py # Redis session management
│   │   └── cache_repository.py   # Response caching
│   └── utils/
│       ├── logger.py
│       └── scraper.py           # Web scraping utilities
└── tests/
    ├── contract/                # API contract tests
    ├── integration/             # Service integration tests
    │   ├── test_skyscanner_integration.py
    │   └── test_search_fallback.py
    └── unit/                    # Unit tests
        ├── test_nlp_service.py
        ├── test_hotel_service.py
        └── test_conversation_service.py

frontend/
├── src/
│   ├── components/              # Atomic design components
│   │   ├── atoms/
│   │   │   ├── Button/
│   │   │   ├── Input/
│   │   │   └── LoadingSpinner/
│   │   ├── molecules/
│   │   │   ├── ChatMessage/
│   │   │   ├── HotelCard/
│   │   │   └── SourceBadge/
│   │   ├── organisms/
│   │   │   ├── ChatWindow/
│   │   │   ├── HotelComparison/
│   │   │   └── ChatInput/
│   │   └── templates/
│   │       └── ChatLayout/
│   ├── pages/
│   │   ├── ChatPage.tsx
│   │   └── ErrorPage.tsx
│   ├── services/                # API clients
│   │   ├── chatApi.ts
│   │   └── hotelApi.ts
│   ├── hooks/
│   │   ├── useChat.ts
│   │   └── useHotelQuery.ts
│   ├── types/                   # TypeScript interfaces
│   │   ├── hotel.ts
│   │   ├── chat.ts
│   │   └── api.ts
│   └── utils/
│       ├── formatters.ts
│       └── validators.ts
└── tests/
    ├── components/              # Component tests
    ├── integration/             # E2E tests
    └── unit/                    # Unit tests

shared/
└── contracts/                   # Shared API contracts
    └── openapi.yaml
```

**Structure Decision**: Web application structure selected based on React frontend + Python backend requirements. Frontend follows atomic design for component reusability. Backend follows clean architecture (Controllers → Services → Repositories) per constitution. Separate directories enable independent frontend/backend development and deployment.

## Complexity Tracking

*No constitution violations - this section is not applicable.*

---

## Phase 0: Outline & Research

**Status**: ⏳ To be completed during `/speckit.plan` execution

**Research Tasks** (to be documented in `research.md`):

1. **NLP Library Selection**
   - Research: spaCy vs. transformers vs. Rasa for intent extraction
   - Decision criteria: accuracy, latency, memory footprint, ease of integration
   - Output: Selected NLP approach with rationale

2. **Skyscanner Integration Method**
   - Research: Official Skyscanner API availability (if exists) vs. web scraping
   - Decision criteria: reliability, terms of service, rate limits, data completeness
   - Output: Integration method with implementation approach

3. **Internet Search Implementation**
   - Research: Search API options (Google Custom Search, Bing, SerpAPI) vs. web scraping
   - Decision criteria: cost, rate limits, result quality, legal compliance
   - Output: Selected search method with integration pattern

4. **Conversation State Management**
   - Research: Redis vs. in-memory storage vs. database for session management
   - Decision criteria: scalability, persistence needs, cost, complexity
   - Output: Storage solution for conversation context

5. **Web Scraping Best Practices**
   - Research: BeautifulSoup vs. Scrapy vs. Playwright for dynamic content
   - Decision criteria: reliability, JavaScript rendering needs, anti-bot handling
   - Output: Scraping strategy and tools

6. **Frontend State Management**
   - Research: Context API vs. Redux vs. Zustand for chat state
   - Decision criteria: complexity, learning curve, app size
   - Output: State management approach

7. **Rate Limiting & Anti-Abuse**
   - Research: FastAPI rate limiting libraries and strategies
   - Decision criteria: effectiveness, ease of implementation, user experience
   - Output: Rate limiting implementation plan

**Output**: `research.md` documenting all decisions with rationales

---

## Phase 1: Design & Contracts

**Status**: ⏳ To be completed after Phase 0

**Deliverables**:

1. **Data Model** (`data-model.md`):
   - Query entity (user input, extracted hotels, intent type)
   - Hotel entity (name, location, amenities, ratings, source)
   - Conversation entity (session ID, message history, context state)
   - Response entity (formatted answer, confidence score, sources)
   - State transitions for conversation flow

2. **API Contracts** (`contracts/`):
   - **POST /api/chat/message**: Send chat message, receive response
   - **GET /api/chat/session/{sessionId}**: Retrieve conversation history
   - **POST /api/chat/compare**: Compare multiple hotels
   - **GET /api/health**: Health check endpoint
   - OpenAPI 3.0 specification with request/response schemas

3. **Developer Quick Start** (`quickstart.md`):
   - Local development setup instructions
   - Environment variables configuration
   - Running tests
   - API testing with sample requests

4. **Agent Context Update**:
   - Run `.specify/scripts/bash/update-agent-context.sh claude`
   - Add NLP library, Skyscanner integration, search API to tech context
   - Update with chosen frontend state management solution

**Output**: Complete design artifacts ready for task breakdown

---

## Phase 2: Task Planning

**Status**: ⏳ Handled by `/speckit.tasks` command (NOT part of `/speckit.plan`)

This phase will break down the design into actionable development tasks with clear acceptance criteria. The `/speckit.tasks` command will generate `tasks.md` based on this plan.

---

## Implementation Notes

### Critical Path
1. Phase 0 research MUST resolve all technical unknowns before Phase 1
2. API contracts MUST be finalized before parallel frontend/backend development
3. Test cases MUST be written and approved before implementation begins (per constitution)

### Integration Points
- Skyscanner integration is external dependency - build abstraction layer for easy fallback
- Search fallback should be transparent to users - same response format
- Frontend-backend communication via REST API only - no direct data access

### Risk Mitigation
- **Skyscanner availability**: Implement circuit breaker pattern, graceful degradation to search
- **NLP accuracy**: Start with simple keyword matching, enhance iteratively
- **Rate limiting**: Monitor usage patterns, adjust limits based on abuse detection
- **Data freshness**: Cache hotel data for 24 hours max, indicate "as of" timestamps to users

### Testing Strategy
1. **Unit tests**: All services, NLP functions, formatting utilities
2. **Integration tests**: Skyscanner integration, search fallback, conversation flow
3. **Contract tests**: API endpoint compliance with OpenAPI spec
4. **E2E tests**: Complete user journeys from spec (ask question → receive answer)
5. **Performance tests**: Query response time, concurrent user handling

### Deployment Considerations
- Backend: Docker container, environment-based configuration
- Frontend: Static build served via CDN or nginx
- Session storage: Redis for persistence across backend instances
- Scaling: Horizontal scaling of backend services, load balancer

---

## Next Steps

1. Execute Phase 0 research and create `research.md`
2. Execute Phase 1 design and create `data-model.md`, `contracts/`, `quickstart.md`
3. Update agent context with finalized technology choices
4. Run `/speckit.tasks` to generate actionable task breakdown
5. Begin TDD implementation following constitution guidelines
