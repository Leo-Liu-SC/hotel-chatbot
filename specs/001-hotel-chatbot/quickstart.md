# Developer Quick Start: Hotel Information Chatbot

**Feature**: `001-hotel-chatbot`
**Last Updated**: 2025-11-29

This guide will help you set up a local development environment for the Hotel Information Chatbot feature.

## Prerequisites

### Required Software

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Python** | 3.11+ | Backend development |
| **Node.js** | 18+ | Frontend development |
| **npm** | 9+ | Frontend package management |
| **Redis** | 7.2+ | Session and cache storage |
| **Git** | 2.x | Version control |

### Optional Tools

- **Docker** (recommended): For containerized Redis and eventual deployment
- **Postman** or **curl**: For API testing
- **VS Code**: Recommended IDE with Python and TypeScript extensions

### Check Your Environment

```bash
# Check Python version
python3 --version  # Should be 3.11 or higher

# Check Node.js version
node --version  # Should be v18 or higher

# Check npm version
npm --version  # Should be 9 or higher

# Check Redis (if installed locally)
redis-cli --version  # Should be 7.2 or higher

# Check Git
git --version
```

---

## Initial Setup

### 1. Clone the Repository

```bash
# Clone the repository (replace with actual repo URL)
git clone https://github.com/yourorg/hotel-chatbot.git
cd hotel-chatbot

# Checkout the feature branch
git checkout 001-hotel-chatbot
```

### 2. Start Redis

**Option A: Using Docker (Recommended)**
```bash
docker run -d \
  --name redis-chatbot \
  -p 6379:6379 \
  redis:7.2-alpine

# Verify Redis is running
docker ps | grep redis-chatbot
```

**Option B: Using Homebrew (macOS)**
```bash
brew install redis
brew services start redis

# Verify Redis is running
redis-cli ping  # Should return "PONG"
```

**Option C: Using apt (Linux)**
```bash
sudo apt update
sudo apt install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Verify Redis is running
redis-cli ping  # Should return "PONG"
```

---

## Backend Setup

### 1. Navigate to Backend Directory

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### 3. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (testing, linting)
pip install -r requirements-dev.txt
```

**Expected packages** (from `research.md`):
- `fastapi>=0.104`
- `uvicorn[standard]>=0.24`
- `spacy>=3.7`
- `httpx>=0.25`
- `beautifulsoup4>=4.12`
- `redis>=5.0`
- `slowapi>=0.1.9`
- `pydantic>=2.0`
- `python-dotenv>=1.0`

### 4. Download spaCy Model

```bash
# Download English language model for NLP
python -m spacy download en_core_web_sm
```

### 5. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
# backend/.env

# Application Settings
PYTHON_ENV=development
DEBUG=True

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
RATE_LIMIT_REDIS_URL=redis://localhost:6379/0

# Session Management
SESSION_TTL=3600  # 1 hour in seconds
MAX_CONVERSATION_EXCHANGES=20

# Search & Scraping
GOOGLE_SEARCH_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_engine_id_here
SKYSCANNER_CACHE_TTL=86400  # 24 hours in seconds

# Rate Limiting
DEFAULT_RATE_LIMIT=10/minute
COMPARISON_RATE_LIMIT=5/minute

# Hotel Comparison
HOTEL_COMPARISON_LIMIT=3

# Logging
LOG_LEVEL=INFO
```

**Getting Google Custom Search API Credentials:**

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable "Custom Search API"
4. Create API credentials (API Key)
5. Go to [Programmable Search Engine](https://programmablesearchengine.google.com/)
6. Create a new search engine
7. Copy the Search Engine ID

### 6. Run Backend Server

```bash
# Development mode with auto-reload
uvicorn src.main:app --reload --port 8000

# Or using the run script (if available)
python -m src.main
```

The backend API should now be running at: `http://localhost:8000`

### 7. Verify Backend Health

```bash
# Health check endpoint
curl http://localhost:8000/api/health

# Expected response:
# {
#   "status": "healthy",
#   "timestamp": "2025-11-29T10:30:00Z",
#   "version": "1.0.0",
#   "services": {
#     "nlp": "operational",
#     "redis": "operational",
#     "skyscanner": "operational",
#     "search": "operational"
#   }
# }
```

### 8. View API Documentation

Open in browser:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## Frontend Setup

### 1. Navigate to Frontend Directory

```bash
# From project root
cd frontend
```

### 2. Install Dependencies

```bash
# Install all npm packages
npm install
```

**Expected packages**:
- `react@^18.2`
- `react-dom@^18.2`
- `react-router-dom@^7`
- `axios@^1.6`
- `typescript@^5`
- `vite@^5`

### 3. Configure Environment Variables

Create a `.env` file in the `frontend/` directory:

```bash
# frontend/.env

# API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Feature Flags (optional)
VITE_ENABLE_DEBUG_MODE=true
VITE_ENABLE_MOCK_API=false
```

### 4. Run Frontend Development Server

```bash
# Start Vite dev server
npm run dev

# Or explicitly specify port
npm run dev -- --port 5173
```

The frontend should now be running at: `http://localhost:5173`

### 5. Verify Frontend

1. Open browser to `http://localhost:5173`
2. You should see the chatbot interface
3. Test sending a message: "Tell me about Marriott Downtown"
4. Verify the response appears

---

## Running Tests

### Backend Tests

```bash
# From backend directory
cd backend

# Activate virtual environment if not already active
source venv/bin/activate

# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=html --cov-report=term

# Run specific test types
pytest tests/unit/              # Unit tests only
pytest tests/integration/       # Integration tests only
pytest tests/contract/          # Contract tests only

# Run tests in watch mode (auto-rerun on file changes)
pytest-watch

# View coverage report
open htmlcov/index.html  # macOS
# Or: xdg-open htmlcov/index.html  # Linux
```

### Frontend Tests

```bash
# From frontend directory
cd frontend

# Run all tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run with coverage
npm run test:coverage

# Run specific test types
npm run test:unit          # Unit tests
npm run test:integration   # Integration tests
npm run test:e2e          # End-to-end tests
```

### Contract Tests

Verify backend implementation matches OpenAPI specification:

```bash
# Backend contract tests
cd backend
pytest tests/contract/ -v

# Should validate:
# - Response schemas match OpenAPI spec
# - Error formats are consistent
# - Status codes are correct
# - Examples from spec work correctly
```

---

## API Testing Examples

### Using curl

**1. Send a chat message:**
```bash
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Tell me about the Marriott Downtown San Francisco"
  }'
```

**2. Send a follow-up message:**
```bash
# Use session_id from previous response
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Does it have a pool?",
    "session_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
  }'
```

**3. Compare hotels:**
```bash
curl -X POST http://localhost:8000/api/chat/compare \
  -H "Content-Type: application/json" \
  -d '{
    "hotel_names": [
      "Marriott Downtown San Francisco",
      "Hilton Garden Inn San Francisco"
    ]
  }'
```

**4. Get conversation history:**
```bash
curl http://localhost:8000/api/chat/session/a1b2c3d4-e5f6-7890-abcd-ef1234567890
```

### Using Python Requests

```python
import requests

# Send a message
response = requests.post(
    "http://localhost:8000/api/chat/message",
    json={
        "message": "Tell me about Marriott Downtown"
    }
)

print(response.json())

# Extract session_id for follow-up
session_id = response.json()["session_id"]

# Follow-up question
follow_up = requests.post(
    "http://localhost:8000/api/chat/message",
    json={
        "message": "What about the gym?",
        "session_id": session_id
    }
)

print(follow_up.json())
```

### Using JavaScript/Axios

```javascript
import axios from 'axios';

const API_BASE = 'http://localhost:8000';

// Send a message
async function testChatbot() {
  const response = await axios.post(`${API_BASE}/api/chat/message`, {
    message: "Tell me about Marriott Downtown"
  });

  console.log(response.data);

  // Follow-up with context
  const followUp = await axios.post(`${API_BASE}/api/chat/message`, {
    message: "What about the pool?",
    session_id: response.data.session_id
  });

  console.log(followUp.data);
}

testChatbot();
```

---

## Debugging & Troubleshooting

### Common Issues

#### 1. Redis Connection Error

**Error**: `redis.exceptions.ConnectionError: Error 111 connecting to localhost:6379`

**Solution**:
```bash
# Check if Redis is running
redis-cli ping

# If not running, start Redis
# Docker:
docker start redis-chatbot

# Homebrew:
brew services start redis

# Linux:
sudo systemctl start redis-server
```

#### 2. spaCy Model Not Found

**Error**: `OSError: [E050] Can't find model 'en_core_web_sm'`

**Solution**:
```bash
# Download the model
python -m spacy download en_core_web_sm

# Verify installation
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('Model loaded successfully')"
```

#### 3. Google Search API Quota Exceeded

**Error**: `429 Too Many Requests` from Google Search API

**Solution**:
- Free tier allows 100 queries/day
- Check your quota in [Google Cloud Console](https://console.cloud.google.com/)
- Consider upgrading to paid tier ($5/1000 queries)
- For development, implement mock responses

#### 4. CORS Issues (Frontend)

**Error**: `CORS policy: No 'Access-Control-Allow-Origin' header`

**Solution**: Verify backend CORS middleware is configured:
```python
# backend/src/main.py
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

#### 5. Module Import Errors

**Error**: `ModuleNotFoundError: No module named 'src'`

**Solution**:
```bash
# Ensure you're in the backend directory
cd backend

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run from backend directory
python -m src.main
```

### Logging & Monitoring

**Backend Logs**:
```bash
# View real-time logs
tail -f logs/app.log

# Or check uvicorn output in terminal
```

**Redis Monitoring**:
```bash
# Monitor Redis commands in real-time
redis-cli monitor

# Check session keys
redis-cli keys "session:*"

# Check cache keys
redis-cli keys "hotel_cache:*"

# Get session data
redis-cli get "session:a1b2c3d4-e5f6-7890-abcd-ef1234567890"
```

---

## Development Workflow

### 1. Feature Development (TDD)

Follow Test-Driven Development per constitution:

```bash
# 1. Write tests first (RED)
# backend/tests/unit/test_hotel_service.py
def test_retrieve_hotel_from_skyscanner():
    # Test case here
    pass

# 2. Run tests - should FAIL
pytest tests/unit/test_hotel_service.py

# 3. Implement feature (GREEN)
# backend/src/services/hotel_service.py
def retrieve_hotel_from_skyscanner(hotel_name):
    # Implementation here
    pass

# 4. Run tests - should PASS
pytest tests/unit/test_hotel_service.py

# 5. Refactor code
# Improve implementation while keeping tests green
```

### 2. API-First Development

```bash
# 1. Review API contract
cat specs/001-hotel-chatbot/contracts/chatbot-api.yaml

# 2. Generate types (frontend)
cd frontend
npx openapi-typescript ../specs/001-hotel-chatbot/contracts/chatbot-api.yaml \
  --output src/types/api.ts

# 3. Implement with mocks (parallel development)
# Frontend: Use mock data matching API contract
# Backend: Implement endpoints to match contract

# 4. Run contract tests
cd backend
pytest tests/contract/ -v

# 5. Integration testing
cd frontend
npm run test:integration
```

### 3. Git Workflow

```bash
# Create feature branch (already done)
git checkout 001-hotel-chatbot

# Create task branch
git checkout -b 001-hotel-chatbot/implement-nlp-service

# Make changes, commit frequently
git add .
git commit -m "Implement NLP intent extraction with spaCy"

# Push to remote
git push origin 001-hotel-chatbot/implement-nlp-service

# Create pull request when ready
```

---

## Code Quality Tools

### Backend Linting & Formatting

```bash
cd backend

# Format code with Black
black src/ tests/

# Lint with Pylint
pylint src/

# Type checking with mypy
mypy src/

# Check imports with isort
isort src/ tests/

# Run all quality checks
./scripts/check-quality.sh  # If available
```

### Frontend Linting & Formatting

```bash
cd frontend

# Format with Prettier
npm run format

# Lint with ESLint
npm run lint

# Type checking
npm run type-check

# Run all quality checks
npm run check-all
```

---

## Performance Testing

### Response Time Testing

```bash
# Using Apache Bench (ab)
ab -n 100 -c 10 -p request.json -T application/json \
  http://localhost:8000/api/chat/message

# Using wrk
wrk -t4 -c10 -d30s --latency \
  -s post.lua \
  http://localhost:8000/api/chat/message
```

### Load Testing

```python
# Using locust (install: pip install locust)
# locustfile.py
from locust import HttpUser, task, between

class ChatbotUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def send_message(self):
        self.client.post("/api/chat/message", json={
            "message": "Tell me about Marriott Downtown"
        })

# Run: locust -f locustfile.py
```

---

## Next Steps

1. ✅ Complete Phase 1 design artifacts
2. ⏳ Run `/speckit.tasks` to generate task breakdown
3. ⏳ Begin TDD implementation:
   - Start with NLP service (intent extraction)
   - Implement Skyscanner scraper
   - Add conversation context management
   - Build frontend components
4. ⏳ Integration and E2E testing
5. ⏳ Deployment preparation

---

## Useful Commands Cheat Sheet

```bash
# Backend
cd backend
source venv/bin/activate          # Activate venv
uvicorn src.main:app --reload     # Start server
pytest                            # Run tests
pytest --cov=src                  # Run with coverage
black src/                        # Format code

# Frontend
cd frontend
npm run dev                       # Start dev server
npm test                          # Run tests
npm run lint                      # Lint code
npm run build                     # Build for production

# Redis
redis-cli ping                    # Check connection
redis-cli keys "*"                # List all keys
redis-cli flushall                # Clear all data (dev only!)
redis-cli monitor                 # Monitor commands

# Docker
docker start redis-chatbot        # Start Redis container
docker stop redis-chatbot         # Stop Redis container
docker logs redis-chatbot         # View Redis logs
```

---

## Resources

- **Feature Spec**: `specs/001-hotel-chatbot/spec.md`
- **Implementation Plan**: `specs/001-hotel-chatbot/plan.md`
- **Data Model**: `specs/001-hotel-chatbot/data-model.md`
- **API Contracts**: `specs/001-hotel-chatbot/contracts/`
- **Research Decisions**: `specs/001-hotel-chatbot/research.md`
- **Constitution**: `.specify/memory/constitution.md`

---

**Quick Start Guide Version**: 1.0.0
**Last Updated**: 2025-11-29
**Status**: ✅ Ready for development
