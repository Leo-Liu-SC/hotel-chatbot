# Hotel Information Chatbot

A full-stack hotel information chatbot built with FastAPI (Python) and React (TypeScript). The chatbot provides intelligent hotel information retrieval, comparison features, and contextual follow-up conversations.

## Features

- 🏨 **Hotel Information Retrieval**: Get detailed information about hotels including amenities, pricing, location, and ratings
- 🔄 **Hotel Comparison**: Compare 2-3 hotels side by side with comprehensive metrics
- 💬 **Contextual Follow-ups**: Ask follow-up questions with natural language understanding
- 🎯 **Targeted Responses**: Get specific answers to specific questions (amenities, price, location, etc.)
- 📍 **Location-Aware**: Correctly matches hotels based on both brand and location
- 🔄 **Multi-Source Data**: Primary→Fallback strategy (Skyscanner → Google Search → Mock Data)
- 💾 **Caching**: 24-hour Redis cache for improved performance
- ⚡ **Fast Response**: Target <500ms NLP processing, <5s total response time

## Architecture

### Backend (Python/FastAPI)
- **Framework**: FastAPI 0.104+
- **NLP**: spaCy 3.7+ with en_core_web_sm model
- **Data Sources**: Skyscanner scraping, Google Custom Search API
- **Cache**: Redis 7.2+ (24-hour TTL)
- **Testing**: pytest with 105 passing tests
- **Architecture**: Clean Architecture (Controllers → Services → Repositories)

### Frontend (React/TypeScript)
- **Framework**: React 18.2+ with TypeScript 5+
- **Build Tool**: Vite 5.0+
- **Routing**: React Router 7
- **HTTP Client**: Axios 1.6+
- **Testing**: Vitest 1.0+
- **Design**: Atomic Design pattern

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Redis 7.2+

### Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# Start Redis
redis-server

# Run the backend
uvicorn src.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Access the Application
- Frontend: http://localhost:5173
- Backend API: http://127.0.0.1:8000
- API Docs: http://127.0.0.1:8000/docs

## Usage Examples

### Single Hotel Query
```
User: "Tell me about Hilton Shenzhen"
Bot: Returns detailed information about Hilton Shenzhen Shekou Nanhai
```

### Hotel Comparison
```
User: "Compare Hilton Shenzhen and Raffles Singapore"
Bot: Returns side-by-side comparison table
```

### Contextual Follow-ups
```
User: "Tell me about Raffles Shenzhen"
Bot: [Returns full hotel info]

User: "What amenities does it have?"
Bot: Returns only the amenities list

User: "How much does it cost?"
Bot: Returns only the price range

User: "Where is it located?"
Bot: Returns only the location details
```

## Testing

### Backend Tests
```bash
cd backend
pytest                                  # Run all tests (105 tests)
pytest --cov=src --cov-report=html     # With coverage report
pytest tests/unit/                     # Unit tests only
pytest tests/integration/              # Integration tests only
pytest tests/contract/                 # API contract tests only
```

### Frontend Tests
```bash
cd frontend
npm test                               # Run all tests
npm run test:coverage                  # With coverage
```

## Project Structure

```
my-speckit-project/
├── backend/                    # Python FastAPI backend
│   ├── src/
│   │   ├── api/               # API routes and middleware
│   │   ├── services/          # Business logic
│   │   ├── models/            # Data models
│   │   ├── repositories/      # Data access layer
│   │   └── utils/             # Utilities
│   └── tests/                 # Backend tests
├── frontend/                   # React TypeScript frontend
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── services/          # API clients
│   │   ├── hooks/             # Custom React hooks
│   │   └── types/             # TypeScript types
│   └── tests/                 # Frontend tests
└── specs/                      # Feature specifications
```

## Available Mock Hotels

The chatbot includes mock data for demonstration:

- **Hilton Shenzhen Shekou Nanhai** (Shenzhen, China)
- **Hilton London Paddington** (London, UK)
- **Hilton Garden Inn San Francisco** (San Francisco, USA)
- **Raffles Shenzhen** (Shenzhen, China)
- **Raffles Hotel Singapore** (Singapore)
- **Marriott Downtown San Francisco** (San Francisco, USA)
- **InterContinental London - The O2** (London, UK)
- **Grand Hyatt San Francisco** (San Francisco, USA)

## Configuration

### Backend Environment Variables (.env)
```bash
REDIS_URL=redis://localhost:6379/0
GOOGLE_SEARCH_API_KEY=your_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_engine_id_here
SESSION_TTL=3600
MAX_CONVERSATION_EXCHANGES=20
```

### Frontend Environment Variables (.env)
```bash
VITE_API_BASE_URL=http://localhost:8000
```

## Key Technologies

- **Backend**: FastAPI, spaCy, Redis, httpx, BeautifulSoup4, pytest
- **Frontend**: React, TypeScript, Vite, Axios, Vitest
- **Infrastructure**: Redis, Docker (optional)

## Development Methodology

- **TDD**: Test-Driven Development with 80%+ coverage requirement
- **API-First**: OpenAPI 3.0 contracts define all endpoints
- **Clean Code**: Follows PEP 8, ESLint, Prettier
- **Git Flow**: Feature branches with conventional commits

## License

MIT License

## Author

yuzhongliu-72

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
