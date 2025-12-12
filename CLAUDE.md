# my-speckit-project Development Guidelines

Auto-generated from all feature plans. Last updated: 2025-11-30

## Active Technologies

### Feature: 001-hotel-chatbot (Hotel Information Chatbot)

**Backend (Python 3.11+)**:
- FastAPI 0.104+ - REST API framework
- spaCy 3.7+ with en_core_web_sm - NLP for intent extraction and entity recognition
- httpx 0.25+ - HTTP client for Skyscanner and web requests
- BeautifulSoup4 4.12+ - Web scraping for Skyscanner integration
- Redis 5.0+ - Session storage and caching (24-hour hotel data cache)
- slowapi 0.1.9+ - Rate limiting (10 req/min default)
- pytest 7.4+ - Testing framework

**Frontend (TypeScript 5+)**:
- React 18.2+ - UI framework
- React Router 7 - Routing and navigation
- Axios 1.6+ - HTTP client for API calls
- Vite 5.0+ - Build tool and dev server
- Vitest 1.0+ - Testing framework
- React Context API - State management (no external library needed)

**Infrastructure**:
- Redis 7.2+ - Session store (1-hour TTL) and cache (24-hour TTL)
- Google Custom Search API - Internet search fallback when Skyscanner unavailable
- Docker - Containerization for deployment

**Architecture Patterns**:
- Backend: Clean architecture (Controllers → Services → Repositories)
- Frontend: Atomic design (Atoms → Molecules → Organisms → Templates → Pages)
- API-First: OpenAPI 3.0 contracts define all endpoints before implementation
- TDD: All features require tests before implementation (80% coverage minimum)

## Project Structure

```text
my-speckit-project/
├── .specify/                    # SpecKit configuration and memory
│   ├── memory/
│   │   └── constitution.md     # Project constitution and principles
│   └── templates/              # Feature templates
├── backend/                     # Python FastAPI backend
│   ├── src/
│   │   ├── api/                # FastAPI endpoints and routes
│   │   ├── services/           # Business logic (NLP, hotel, conversation)
│   │   ├── models/             # Data models (Query, Hotel, Conversation)
│   │   ├── repositories/       # Data access (Redis session, cache)
│   │   └── utils/              # Utilities (logging, scraping)
│   ├── tests/
│   │   ├── unit/               # Unit tests
│   │   ├── integration/        # Integration tests
│   │   └── contract/           # API contract tests
│   └── requirements.txt
├── frontend/                    # React TypeScript frontend
│   ├── src/
│   │   ├── components/         # Atomic design components
│   │   │   ├── atoms/          # Button, Input, LoadingSpinner
│   │   │   ├── molecules/      # ChatMessage, HotelCard
│   │   │   ├── organisms/      # ChatWindow, HotelComparison
│   │   │   └── templates/      # ChatLayout
│   │   ├── pages/              # ChatPage, ErrorPage
│   │   ├── services/           # API clients (chatApi, hotelApi)
│   │   ├── hooks/              # Custom hooks (useChat, useHotelQuery)
│   │   └── types/              # TypeScript interfaces
│   ├── tests/
│   └── package.json
├── specs/                       # Feature specifications
│   └── 001-hotel-chatbot/
│       ├── spec.md             # Feature specification (WHAT)
│       ├── plan.md             # Implementation plan (HOW)
│       ├── research.md         # Technical decisions
│       ├── data-model.md       # Core entities and relationships
│       ├── quickstart.md       # Developer setup guide
│       └── contracts/          # API contracts
│           ├── chatbot-api.yaml  # OpenAPI 3.0 specification
│           └── README.md
└── README.md
```

## Commands

### Backend Commands
```bash
# Development
cd backend
source venv/bin/activate
uvicorn src.main:app --reload --port 8000

# Testing
pytest                                  # Run all tests
pytest --cov=src --cov-report=html     # With coverage
pytest tests/unit/                     # Unit tests only
pytest tests/contract/                 # Contract tests only

# Code Quality
black src/ tests/                      # Format code
pylint src/                            # Lint code
mypy src/                              # Type checking
```

### Frontend Commands
```bash
# Development
cd frontend
npm run dev                            # Start dev server

# Testing
npm test                               # Run all tests
npm run test:coverage                  # With coverage
npm run test:unit                      # Unit tests only

# Code Quality
npm run lint                           # ESLint
npm run format                         # Prettier
npm run type-check                     # TypeScript validation
```

### Redis Commands
```bash
redis-cli ping                         # Check connection
redis-cli keys "session:*"             # List sessions
redis-cli keys "hotel_cache:*"         # List cached hotels
redis-cli monitor                      # Monitor commands
```

## Code Style

### Python (Backend)
- **Formatter**: Black with 88 character line length
- **Linter**: Pylint with project-specific rules
- **Type Hints**: Required for all function signatures
- **Docstrings**: Google style for all public functions
- **Imports**: Organized with isort (stdlib → third-party → local)
- **Naming**: snake_case for functions/variables, PascalCase for classes

### TypeScript (Frontend)
- **Formatter**: Prettier with 2-space indentation
- **Linter**: ESLint with React and TypeScript rules
- **Types**: Strict mode enabled, no implicit any
- **Components**: Functional components with TypeScript interfaces
- **Naming**: camelCase for variables/functions, PascalCase for components
- **File Structure**: One component per file, index.ts for barrel exports

## Recent Changes

- 001-hotel-chatbot: Added

<!-- MANUAL ADDITIONS START -->

## Key Implementation Notes

### NLP & Intent Classification
- Use spaCy's `en_core_web_sm` model for entity recognition
- Intent types: SINGLE_HOTEL_INFO, HOTEL_COMPARISON, FOLLOW_UP, CLARIFICATION_NEEDED, UNKNOWN
- Target <500ms for NLP processing to meet 5-second total response time
- Confidence threshold: <0.6 triggers clarification request

### Data Retrieval Strategy
1. **Primary**: Skyscanner web scraping (httpx + BeautifulSoup4)
   - Rate limit: 1 request per 2 seconds
   - Cache results for 24 hours
   - Circuit breaker: Skip to search after 3 failures
2. **Fallback**: Google Custom Search API
   - Free tier: 100 queries/day
   - Query format: `"[Hotel Name]" hotel [location] amenities reviews`
   - Cache results for 24 hours

### Conversation Context Management
- Session storage: Redis with 1-hour TTL
- Key pattern: `session:{session_id}`
- Max 20 exchanges per session (enforced)
- Context includes: last_mentioned_hotels, active_comparison, pending_clarification

### Rate Limiting (slowapi)
- Default: 10 requests/minute per IP
- Comparison endpoint: 5 requests/minute (more expensive)
- Health endpoint: No limit
- 429 response includes `retry_after` field

### Error Handling Standards
All errors return consistent JSON format:
```json
{
  "error": "Human-readable message",
  "error_code": "MACHINE_READABLE_CODE",
  "details": "Additional context (optional)",
  "retry_after": 60
}
```

Error codes: INVALID_INPUT, MESSAGE_TOO_LONG, RATE_LIMIT_EXCEEDED, SESSION_NOT_FOUND, HOTEL_NOT_FOUND, INVALID_COMPARISON_COUNT, INTERNAL_ERROR, SERVICE_UNAVAILABLE

### Testing Requirements (Constitution)
- **TDD Mandatory**: Tests before implementation (Red-Green-Refactor)
- **Coverage Minimum**: 80% for both frontend and backend
- **Contract Tests**: Verify API compliance with OpenAPI spec
- **Test Types**: Unit → Integration → Contract → E2E

### API-First Development (Constitution)
1. OpenAPI contract defines all endpoints BEFORE implementation
2. Frontend uses mocked responses during parallel development
3. Backend implements to match contract exactly
4. Contract tests verify compliance on both sides

## Environment Variables Required

### Backend (.env)
```bash
REDIS_URL=redis://localhost:6379/0
GOOGLE_SEARCH_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_engine_id_here
SESSION_TTL=3600
MAX_CONVERSATION_EXCHANGES=20
SKYSCANNER_CACHE_TTL=86400
DEFAULT_RATE_LIMIT=10/minute
HOTEL_COMPARISON_LIMIT=3
```

### Frontend (.env)
```bash
VITE_API_BASE_URL=http://localhost:8000
```

## Success Criteria (From Spec)
- SC-001: 90% of queries return results within 5 seconds
- SC-002: 95% success rate retrieving hotel information
- SC-004: 85% correct interpretation of natural language queries
- SC-006: 90% correct context maintenance for follow-ups
- SC-007: 100% source attribution (Skyscanner vs. internet)

## Related Documentation
- Constitution: `.specify/memory/constitution.md`
- Feature Spec: `specs/001-hotel-chatbot/spec.md`
- Implementation Plan: `specs/001-hotel-chatbot/plan.md`
- Research Decisions: `specs/001-hotel-chatbot/research.md`
- Data Model: `specs/001-hotel-chatbot/data-model.md`
- API Contracts: `specs/001-hotel-chatbot/contracts/chatbot-api.yaml`
- Quick Start: `specs/001-hotel-chatbot/quickstart.md`

<!-- MANUAL ADDITIONS END -->
