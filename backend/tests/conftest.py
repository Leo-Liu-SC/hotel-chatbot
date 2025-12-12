"""
Hotel Information Chatbot - Pytest Configuration
Feature: 001-hotel-chatbot

Global pytest configuration and fixtures for all tests.
"""

import os
import pytest

# Configure test environment before any imports
os.environ["DEFAULT_RATE_LIMIT"] = "1000/minute"  # Very high limit for tests
os.environ["REDIS_URL"] = "redis://localhost:6379/1"  # Use test database


@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """
    Setup test environment before running tests.

    This fixture runs once per test session and configures:
    - High rate limits to prevent test failures
    - Test Redis database (db=1 instead of db=0)
    """
    # Already set above, but ensure they're set
    os.environ["DEFAULT_RATE_LIMIT"] = "1000/minute"
    os.environ["REDIS_URL"] = "redis://localhost:6379/1"

    yield

    # Cleanup after all tests
    pass
