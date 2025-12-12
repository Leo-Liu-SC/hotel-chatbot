# Tasks: Hotel Information Chatbot

**Feature**: `001-hotel-chatbot`
**Input**: Design documents from `/specs/001-hotel-chatbot/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

**Path Convention**: Web app structure with `backend/` and `frontend/` directories

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3, US4, or SETUP/FOUND for infrastructure)
- **TDD**: Test tasks MUST be completed and FAIL before implementation begins

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create backend project structure per plan.md in `backend/` with src/, tests/, requirements.txt
- [ ] T002 Create frontend project structure per plan.md in `frontend/` with src/, tests/, package.json
- [ ] T003 [P] Initialize Python virtual environment and install dependencies (FastAPI, spaCy, httpx, BeautifulSoup4, redis, slowapi, pytest)
- [ ] T004 [P] Initialize Node.js project and install dependencies (React 18, React Router 7, Axios, Vite, Vitest)
- [ ] T005 [P] Download spaCy en_core_web_sm model: `python -m spacy download en_core_web_sm`
- [ ] T006 [P] Setup Redis using Docker: `docker run -d --name redis-chatbot -p 6379:6379 redis:7.2-alpine`
- [ ] T007 [P] Configure ESLint, Prettier for frontend (per CLAUDE.md code style)
- [ ] T008 [P] Configure Black, Pylint, mypy for backend (per CLAUDE.md code style)
- [ ] T009 Create .env templates for backend and frontend per quickstart.md
- [ ] T010 [P] Setup pytest configuration in backend/pytest.ini with coverage settings (80% minimum)
- [ ] T011 [P] Setup Vitest configuration in frontend/vitest.config.ts

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Backend Foundation

- [ ] T012 Create base FastAPI application in `backend/src/main.py` with CORS middleware per quickstart.md
- [ ] T013 Implement Redis connection manager in `backend/src/repositories/redis_client.py`
- [ ] T014 Create error response models in `backend/src/models/error.py` per OpenAPI error schema
- [ ] T015 Implement rate limiting middleware in `backend/src/api/middleware/rate_limit.py` using slowapi
- [ ] T016 Create structured logger utility in `backend/src/utils/logger.py` with JSON format
- [ ] T017 Implement health check endpoint GET /api/health in `backend/src/api/routes/health.py` per contract
- [ ] T018 Create base data models: Query in `backend/src/models/query.py`
- [ ] T019 [P] Create base data models: Hotel in `backend/src/models/hotel.py`
- [ ] T020 [P] Create base data models: Conversation in `backend/src/models/conversation.py`
- [ ] T021 [P] Create base data models: Response in `backend/src/models/response.py`
- [ ] T022 Implement session repository in `backend/src/repositories/session_repository.py` with Redis (1-hour TTL)
- [ ] T023 [P] Implement cache repository in `backend/src/repositories/cache_repository.py` with Redis (24-hour TTL)

### Frontend Foundation

- [ ] T024 Create API client base configuration in `frontend/src/services/api.ts` with Axios and base URL
- [ ] T025 Create TypeScript interfaces from OpenAPI spec in `frontend/src/types/api.ts`
- [ ] T026 Implement ChatContext provider in `frontend/src/contexts/ChatContext.tsx` per research.md
- [ ] T027 Create useChat custom hook in `frontend/src/hooks/useChat.ts`
- [ ] T028 [P] Create base atomic components: Button in `frontend/src/components/atoms/Button/`
- [ ] T029 [P] Create base atomic components: Input in `frontend/src/components/atoms/Input/`
- [ ] T030 [P] Create base atomic components: LoadingSpinner in `frontend/src/components/atoms/LoadingSpinner/`
- [ ] T031 Create ChatLayout template in `frontend/src/components/templates/ChatLayout/`
- [ ] T032 Create ErrorPage in `frontend/src/pages/ErrorPage.tsx`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Ask About Single Hotel (Priority: P1) 🎯 MVP

**Goal**: Users can ask about a specific hotel and receive information from Skyscanner or internet search

**Independent Test**: Ask "Tell me about Marriott Downtown" and verify chatbot returns hotel information with source attribution

### Tests for User Story 1 (TDD - Write FIRST, ensure FAIL)

- [ ] T033 [P] [US1] Contract test for POST /api/chat/message in `backend/tests/contract/test_chat_api.py`
- [ ] T034 [P] [US1] Unit test for NLP intent extraction in `backend/tests/unit/test_nlp_service.py`
- [ ] T035 [P] [US1] Unit test for hotel name extraction in `backend/tests/unit/test_nlp_service.py`
- [ ] T036 [P] [US1] Unit test for Skyscanner scraping in `backend/tests/unit/test_skyscanner_service.py`
- [ ] T037 [P] [US1] Integration test for Skyscanner fallback to search in `backend/tests/integration/test_hotel_retrieval.py`
- [ ] T038 [P] [US1] Unit test for response formatting in `backend/tests/unit/test_conversation_service.py`
- [ ] T039 [P] [US1] Frontend component test for ChatMessage in `frontend/tests/components/ChatMessage.test.tsx`
- [ ] T040 [P] [US1] Frontend integration test for single hotel query in `frontend/tests/integration/chatFlow.test.tsx`

### Backend Implementation for User Story 1

- [ ] T041 [US1] Implement NLP service for intent extraction in `backend/src/services/nlp_service.py` using spaCy
  - Implement `extract_intent(text: str)` -> IntentType
  - Implement `extract_hotel_names(text: str)` -> List[str]
  - Target <500ms processing time
- [ ] T042 [US1] Implement Skyscanner scraper in `backend/src/services/skyscanner_service.py` using httpx + BeautifulSoup4
  - Implement `scrape_hotel_info(hotel_name: str)` -> Hotel
  - Add rate limiting (1 req/2 seconds)
  - Add circuit breaker (skip after 3 failures)
  - Respect robots.txt
- [ ] T043 [US1] Implement Google Search service in `backend/src/services/search_service.py`
  - Implement `search_hotel_info(hotel_name: str)` -> Hotel
  - Use Google Custom Search API
  - Handle 100 queries/day limit
  - Cache results for 24 hours
- [ ] T044 [US1] Implement hotel service orchestrator in `backend/src/services/hotel_service.py`
  - Implement `get_hotel_info(hotel_name: str)` -> Hotel
  - Try Skyscanner first, fallback to search
  - Use cache repository (24-hour TTL)
  - Track data sources
- [ ] T045 [US1] Implement conversation service in `backend/src/services/conversation_service.py`
  - Implement `process_message(message: str, session_id: Optional[str])` -> Response
  - Use session repository for context
  - Format response with markdown per contract examples
  - Enforce 20 exchange limit
- [ ] T046 [US1] Implement POST /api/chat/message endpoint in `backend/src/api/routes/chat.py`
  - Use ChatMessageRequest/ChatMessageResponse schemas
  - Call conversation service
  - Handle all error cases per contract
  - Return 200 with formatted response
- [ ] T047 [US1] Add request validation for message length (≤500 chars) in chat route
- [ ] T048 [US1] Add error handling for NLP failures in conversation service
- [ ] T049 [US1] Add logging for all hotel data retrievals with source attribution

### Frontend Implementation for User Story 1

- [ ] T050 [P] [US1] Implement ChatMessage molecule in `frontend/src/components/molecules/ChatMessage/`
  - Support user and assistant roles
  - Render markdown responses
  - Display timestamp
- [ ] T051 [P] [US1] Implement HotelCard molecule in `frontend/src/components/molecules/HotelCard/`
  - Display hotel name, location, rating
  - Show amenities list
  - Display price range
- [ ] T052 [P] [US1] Implement SourceBadge molecule in `frontend/src/components/molecules/SourceBadge/`
  - Display "Skyscanner" or "Google Search" badge
  - Show retrieval timestamp
- [ ] T053 [US1] Implement ChatWindow organism in `frontend/src/components/organisms/ChatWindow/`
  - Display message history
  - Auto-scroll to bottom on new messages
  - Show loading spinner during request
- [ ] T054 [US1] Implement ChatInput organism in `frontend/src/components/organisms/ChatInput/`
  - Text input with 500 character limit
  - Send button
  - Enter key to send
  - Display character count
- [ ] T055 [US1] Implement chatApi service in `frontend/src/services/chatApi.ts`
  - `sendMessage(request: ChatMessageRequest)` -> ChatMessageResponse
  - Handle API errors
  - Show user-friendly error messages
- [ ] T056 [US1] Implement useHotelQuery custom hook in `frontend/src/hooks/useHotelQuery.ts`
  - Manage loading state
  - Handle errors
  - Store session ID
- [ ] T057 [US1] Create ChatPage in `frontend/src/pages/ChatPage.tsx`
  - Use ChatLayout template
  - Integrate ChatWindow and ChatInput
  - Use ChatContext for state
- [ ] T058 [US1] Add error boundary for API failures in ChatPage
- [ ] T059 [US1] Add loading states for all async operations

**Checkpoint**: User Story 1 is fully functional - users can ask about single hotels and receive responses

---

## Phase 4: User Story 2 - Compare Multiple Hotels (Priority: P2)

**Goal**: Users can compare 2-3 hotels side-by-side with structured output

**Independent Test**: Ask "Compare Marriott Downtown and Hilton Garden Inn" and verify comparison table is displayed

### Tests for User Story 2 (TDD - Write FIRST, ensure FAIL)

- [ ] T060 [P] [US2] Contract test for POST /api/chat/compare in `backend/tests/contract/test_compare_api.py`
- [ ] T061 [P] [US2] Unit test for comparison intent detection in `backend/tests/unit/test_nlp_service.py`
- [ ] T062 [P] [US2] Unit test for multi-hotel retrieval in `backend/tests/unit/test_hotel_service.py`
- [ ] T063 [P] [US2] Unit test for comparison table formatting in `backend/tests/unit/test_conversation_service.py`
- [ ] T064 [P] [US2] Frontend component test for HotelComparison in `frontend/tests/components/HotelComparison.test.tsx`
- [ ] T065 [P] [US2] Frontend integration test for hotel comparison in `frontend/tests/integration/hotelComparison.test.tsx`

### Backend Implementation for User Story 2

- [ ] T066 [US2] Extend NLP service to detect HOTEL_COMPARISON intent in `backend/src/services/nlp_service.py`
  - Detect "compare", "versus", "vs" keywords
  - Extract 2-3 hotel names
  - Return CLARIFICATION_NEEDED if >3 hotels
- [ ] T067 [US2] Extend hotel service for batch retrieval in `backend/src/services/hotel_service.py`
  - Implement `get_multiple_hotels(hotel_names: List[str])` -> List[Hotel]
  - Fetch hotels in parallel (respect rate limits)
  - Return partial results if some hotels not found
- [ ] T068 [US2] Implement comparison formatter in `backend/src/services/conversation_service.py`
  - Generate markdown comparison table
  - Compare: rating, price, amenities, location
  - Handle missing data gracefully
- [ ] T069 [US2] Implement POST /api/chat/compare endpoint in `backend/src/api/routes/chat.py`
  - Use HotelComparisonRequest/Response schemas
  - Validate 2-3 hotels requirement
  - Return 400 if <2 or >3 hotels
- [ ] T070 [US2] Add validation for hotel comparison limit (max 3) in comparison endpoint
- [ ] T071 [US2] Handle "compare" intent in POST /api/chat/message flow
  - Detect comparison queries in natural language
  - Route to comparison logic
  - Format as comparison table in response
- [ ] T072 [US2] Add error handling for hotels not found in comparison

### Frontend Implementation for User Story 2

- [ ] T073 [US2] Implement HotelComparison organism in `frontend/src/components/organisms/HotelComparison/`
  - Display comparison table
  - Render checkmarks/X marks for amenities
  - Highlight differences
  - Show source for each hotel
- [ ] T074 [US2] Extend chatApi service with `compareHotels(request: HotelComparisonRequest)` in `frontend/src/services/chatApi.ts`
- [ ] T075 [US2] Update ChatWindow to render HotelComparison component for comparison responses
- [ ] T076 [US2] Add comparison examples to UI (optional: "Try: Compare Marriott and Hilton")

**Checkpoint**: User Stories 1 AND 2 both work independently - users can ask about single hotels or compare multiple

---

## Phase 5: User Story 4 - Handle Information Unavailability (Priority: P2)

**Goal**: Gracefully handle queries for hotels with no available information

**Independent Test**: Ask about a fictional hotel and verify helpful error message is returned

**Note**: Implementing US4 before US3 because error handling is more critical than contextual follow-ups for MVP

### Tests for User Story 4 (TDD - Write FIRST, ensure FAIL)

- [ ] T077 [P] [US4] Unit test for hotel not found scenario in `backend/tests/unit/test_hotel_service.py`
- [ ] T078 [P] [US4] Unit test for partial data handling in `backend/tests/unit/test_conversation_service.py`
- [ ] T079 [P] [US4] Integration test for all-sources-fail scenario in `backend/tests/integration/test_hotel_retrieval.py`
- [ ] T080 [P] [US4] Frontend component test for error messages in `frontend/tests/components/ChatMessage.test.tsx`

### Backend Implementation for User Story 4

- [ ] T081 [US4] Implement graceful fallback in hotel service when Skyscanner AND search fail
  - Return friendly message: "I couldn't find information about [Hotel Name]"
  - Suggest trying a different search
  - Log failure for debugging
- [ ] T082 [US4] Implement partial data indicator in conversation service
  - Clearly mark which fields are available/missing
  - Example: "Rating: ⭐ 4.2 | Amenities: Not available"
- [ ] T083 [US4] Add suggestion logic for similar hotels (optional enhancement)
  - Use NLP to suggest nearby or similarly-named hotels
  - Example: "Did you mean Marriott Marquis?"
- [ ] T084 [US4] Handle ambiguous hotel names in NLP service
  - Detect multiple matches
  - Return CLARIFICATION_NEEDED intent
  - Generate clarification question
- [ ] T085 [US4] Implement clarification flow in conversation service
  - Store pending clarification in session context
  - Generate numbered options for user
  - Parse user selection in next message

### Frontend Implementation for User Story 4

- [ ] T086 [US4] Style error messages distinctly in ChatMessage component
  - Use warning/error colors
  - Show helpful icon
  - Make actionable suggestions prominent
- [ ] T087 [US4] Add "Try again" button for failed queries in ChatWindow
- [ ] T088 [US4] Display partial hotel data gracefully in HotelCard
  - Show "N/A" for missing fields
  - Add tooltips explaining missing data

**Checkpoint**: Error handling complete - system gracefully handles unavailable information

---

## Phase 6: User Story 3 - Contextual Follow-ups (Priority: P3)

**Goal**: Maintain conversation context for follow-up questions without repeating hotel names

**Independent Test**: Ask about a hotel, then ask "Does it have a pool?" without mentioning hotel name

### Tests for User Story 3 (TDD - Write FIRST, ensure FAIL)

- [ ] T089 [P] [US3] Unit test for FOLLOW_UP intent detection in `backend/tests/unit/test_nlp_service.py`
- [ ] T090 [P] [US3] Unit test for context resolution in `backend/tests/unit/test_conversation_service.py`
- [ ] T091 [P] [US3] Integration test for multi-turn conversation in `backend/tests/integration/test_conversation_flow.py`
- [ ] T092 [P] [US3] Frontend integration test for contextual follow-ups in `frontend/tests/integration/contextualChat.test.tsx`

### Backend Implementation for User Story 3

- [ ] T093 [US3] Implement FOLLOW_UP intent detection in NLP service
  - Detect pronouns: "it", "that hotel", "this one"
  - Detect questions without hotel names
  - Require context from session
- [ ] T094 [US3] Implement context resolution in conversation service
  - Load last_mentioned_hotels from session
  - Use most recent hotel as "it" reference
  - Update context after each exchange
- [ ] T095 [US3] Implement GET /api/chat/session/{sessionId} endpoint in `backend/src/api/routes/chat.py`
  - Return conversation history per ConversationHistory schema
  - Include current context
  - Return 404 if session not found or expired
- [ ] T096 [US3] Add context tracking to session repository
  - Update last_mentioned_hotels after each query
  - Track active_comparison for comparison queries
  - Store pending_clarification for ambiguous queries
- [ ] T097 [US3] Handle context ambiguity in conversation service
  - If context unclear, ask for clarification
  - Example: "Which hotel are you asking about?"
- [ ] T098 [US3] Implement session expiration handling (1-hour TTL)
  - Return error if session expired
  - Create new session transparently in frontend

### Frontend Implementation for User Story 3

- [ ] T099 [US3] Implement session persistence in ChatContext
  - Store session_id in React state
  - Pass session_id with all follow-up messages
  - Handle session expiration
- [ ] T100 [US3] Display conversation history on page load using session API
  - Check for existing session_id in localStorage
  - Fetch and restore previous conversation
  - Resume context seamlessly
- [ ] T101 [US3] Add visual indicator for contextual queries in ChatMessage
  - Show "Continuing from: Marriott Downtown" hint
  - Help users understand context

**Checkpoint**: All user stories functional - users can have natural conversations with context

---

## Phase 7: GET /api/chat/session Endpoint (Cross-Story)

**Goal**: Enable conversation history retrieval for debugging and user experience

### Tests (TDD - Write FIRST, ensure FAIL)

- [ ] T102 [P] Contract test for GET /api/chat/session/{sessionId} in `backend/tests/contract/test_session_api.py`
- [ ] T103 [P] Integration test for session retrieval in `backend/tests/integration/test_session_management.py`

### Implementation

- [ ] T104 Verify GET /api/chat/session/{sessionId} endpoint is complete (should be done in T095)
- [ ] T105 Add session expiration tests for 1-hour TTL
- [ ] T106 Frontend service for session retrieval in `frontend/src/services/chatApi.ts`

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T107 [P] Add comprehensive inline documentation to all backend services
- [ ] T108 [P] Add JSDoc comments to all frontend components and hooks
- [ ] T109 Run full test suite and ensure 80% coverage minimum (backend + frontend)
- [ ] T110 [P] Add performance logging for all API endpoints (target <5s for 90% queries)
- [ ] T111 [P] Add Prometheus/metrics endpoints for monitoring (optional)
- [ ] T112 Security review: Check for XSS, SQL injection, command injection vulnerabilities
- [ ] T113 [P] Run linting on all backend code: `black`, `pylint`, `mypy`
- [ ] T114 [P] Run linting on all frontend code: ESLint, Prettier, TypeScript validation
- [ ] T115 Validate quickstart.md setup instructions work end-to-end
- [ ] T116 Create README.md at repository root with project overview
- [ ] T117 [P] Add API documentation generation from OpenAPI spec using Redoc
- [ ] T118 Performance optimization: Review and optimize slow queries/endpoints
- [ ] T119 Add rate limit monitoring and alerting
- [ ] T120 Create production deployment guide (Docker Compose or Kubernetes)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all user stories**
- **User Stories (Phase 3-6)**: All depend on Foundational phase completion
  - US1 (Phase 3): Can start after Foundational - **No dependencies on other stories**
  - US2 (Phase 4): Can start after Foundational - Integrates with US1 but independently testable
  - US4 (Phase 5): Can start after Foundational - **No dependencies on other stories**
  - US3 (Phase 6): Can start after Foundational - Uses context from any prior conversation
- **Polish (Phase 8)**: Depends on desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: No dependencies beyond Foundational - Core MVP functionality
- **User Story 2 (P2)**: Extends US1's NLP and hotel services but independently testable
- **User Story 4 (P2)**: No dependencies beyond Foundational - Error handling is orthogonal
- **User Story 3 (P3)**: Uses session management from Foundational - Works with any prior conversation

### Within Each User Story (TDD Workflow)

1. **Write Tests FIRST** (T033-T040 for US1, T060-T065 for US2, etc.)
2. **Run Tests - Ensure they FAIL** (Red phase)
3. **Implement Backend** (Models → Services → Endpoints)
4. **Implement Frontend** (Atoms → Molecules → Organisms → Pages)
5. **Run Tests - Ensure they PASS** (Green phase)
6. **Refactor** (while keeping tests passing)
7. **Checkpoint**: Verify user story works independently

### Parallel Opportunities

**Within Setup (Phase 1)**:
- T003 (Python setup) || T004 (Node setup) || T005 (spaCy) || T006 (Redis) || T007 (ESLint) || T008 (Linting) || T010 (pytest) || T011 (Vitest)

**Within Foundational (Phase 2)**:
- T018-T021 (data models) can run in parallel
- T022 || T023 (repositories) can run in parallel
- T028-T030 (atomic components) can run in parallel

**User Stories (After Foundational)**:
- US1 (Phase 3) || US2 (Phase 4) || US4 (Phase 5) can all start in parallel if team capacity allows
- US3 (Phase 6) can start in parallel after Foundational

**Within User Story Tests**:
- All test tasks marked [P] can run in parallel (T033-T040 for US1, etc.)

**Within User Story Frontend**:
- Atom/molecule components marked [P] can run in parallel (T050-T052 for US1)

**Polish Phase**:
- T107 || T108 || T113 || T114 || T117 (documentation and linting) can run in parallel

---

## Implementation Strategy

### MVP First (Minimum Viable Product)

**Goal**: Get basic single-hotel query working end-to-end

1. ✅ Complete Phase 1: Setup (~2-3 days)
2. ✅ Complete Phase 2: Foundational (~3-5 days) - **CRITICAL BLOCKER**
3. ✅ Complete Phase 3: User Story 1 (~5-7 days)
4. **STOP and VALIDATE**: Test US1 independently
   - Ask: "Tell me about Marriott Downtown"
   - Verify: Response with hotel info and source attribution
   - Verify: <5 second response time
5. Demo/Deploy MVP if ready

**Total MVP Estimate**: 10-15 days (1 developer) or 5-8 days (2 developers in parallel)

### Incremental Delivery

1. **Foundation** (Phases 1-2) → Foundation ready, APIs functional
2. **+US1** (Phase 3) → Deploy/Demo - Users can ask about hotels ✅ **MVP ACHIEVED**
3. **+US2** (Phase 4) → Deploy/Demo - Users can compare hotels
4. **+US4** (Phase 5) → Deploy/Demo - Graceful error handling
5. **+US3** (Phase 6) → Deploy/Demo - Natural conversation flow
6. **Polish** (Phase 8) → Production-ready release

Each story adds value without breaking previous stories.

### Parallel Team Strategy (2+ Developers)

**Team completes Setup + Foundational together** (~5-8 days)

Then split:
- **Developer A**: User Story 1 (Phase 3) - 5-7 days
- **Developer B**: User Story 4 (Phase 5) - 3-4 days, then User Story 2 (Phase 4) - 4-5 days

After US1 complete:
- **Developer A**: User Story 3 (Phase 6) - 4-5 days
- **Developer B**: Polish (Phase 8) - ongoing

**Parallel Team Estimate**: 8-12 days to MVP, 12-17 days to full v1.0

---

## Success Criteria Tracking

Map tasks to success criteria from spec.md:

- **SC-001** (90% queries <5s): Track in T110 (performance logging)
- **SC-002** (95% success rate): Track in T049 (logging), validate in T109 (test coverage)
- **SC-004** (85% NLP accuracy): Validate in T034-T035 (NLP tests), track in production
- **SC-006** (90% context maintained): Validate in T089-T091 (follow-up tests)
- **SC-007** (100% source attribution): Validate in T033 (contract tests), T049 (logging)

---

## Notes

- **[P] tasks** = Different files, no dependencies, can run in parallel
- **[Story] label** = Maps task to specific user story for traceability
- **TDD Mandatory**: Tests MUST be written first and FAIL before implementation (Constitution)
- **API-First**: All endpoints defined in contracts/chatbot-api.yaml before implementation
- **80% Coverage**: Minimum code coverage required (tracked in T109)
- **Independent Stories**: Each user story should be completable and testable independently
- **Commit Strategy**: Commit after each task or logical group of tasks
- **Checkpoints**: STOP at checkpoints to validate story works independently before proceeding

---

## Task Completion Tracking

**Total Tasks**: 120
- **Setup**: 11 tasks (T001-T011)
- **Foundational**: 21 tasks (T012-T032)
- **User Story 1**: 27 tasks (T033-T059) 🎯 MVP
- **User Story 2**: 17 tasks (T060-T076)
- **User Story 4**: 12 tasks (T077-T088)
- **User Story 3**: 13 tasks (T089-T101)
- **Session API**: 5 tasks (T102-T106)
- **Polish**: 14 tasks (T107-T120)

**Estimated Total Effort**:
- 1 developer, sequential: 20-30 days
- 2 developers, parallel: 12-17 days
- 3 developers, parallel: 10-14 days

---

**Tasks Generated**: 2025-11-30
**Based on**: spec.md v1.0, plan.md v1.0, data-model.md v1.0, contracts/chatbot-api.yaml v1.0
**Status**: ✅ Ready for implementation - Begin with Phase 1 Setup
