"""
Hotel Information Chatbot - Main FastAPI Application
Feature: 001-hotel-chatbot

This is the main entry point for the FastAPI backend server.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging

from src.utils.logger import setup_logger
from src.api.middleware.rate_limit import setup_rate_limiting
from src.repositories.redis_client import get_redis_client, close_redis_client
from src.api.routes import health, chat

# Setup logger
logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown events for the FastAPI application.
    """
    # Startup
    logger.info("Starting Hotel Information Chatbot API...")
    logger.info("Initializing services...")

    # Initialize Redis connection
    try:
        redis_client = await get_redis_client()
        logger.info("Redis connection established")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}", exc_info=True)
        raise

    yield

    # Shutdown
    logger.info("Shutting down Hotel Information Chatbot API...")
    await close_redis_client()
    logger.info("Redis connection closed")


# Create FastAPI application
app = FastAPI(
    title="Hotel Information Chatbot API",
    description=(
        "REST API for a conversational chatbot that answers natural language "
        "questions about hotels. Data is retrieved from Skyscanner.net as the "
        "primary source, with automatic fallback to internet search."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS middleware
# Allow frontend (Vite dev server) to make requests to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server default port
        "http://localhost:3000",  # Alternative frontend port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Configure rate limiting
setup_rate_limiting(app)

# Include routers
app.include_router(health.router)
app.include_router(chat.router)


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint returning API information.

    Returns:
        dict: API metadata including name, version, and documentation links
    """
    return {
        "name": "Hotel Information Chatbot API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
    }


if __name__ == "__main__":
    import uvicorn

    # Run the server with auto-reload for development
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
