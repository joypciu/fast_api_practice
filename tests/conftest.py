# tests/conftest.py
# Pytest configuration and shared fixtures
# Fixtures defined here are available to all test files

import pytest
import asyncio
from httpx import AsyncClient
from pymongo import AsyncMongoClient
import redis.asyncio as redis
from beanie import init_beanie

from main import app
from database import db, redis_client
from schemas import Blog, User


@pytest.fixture(scope="session")
def event_loop():
    """
    Create an instance of the default event loop for the test session.
    This is needed for async tests.
    """
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
async def test_db():
    """
    Test database fixture.
    Creates a separate test database for testing.
    """
    # Use test database
    test_client = AsyncMongoClient("mongodb://localhost:27017")
    test_database = test_client.test_blog_api

    # Initialize Beanie with test models
    await init_beanie(database=test_database, document_models=[Blog, User])

    yield test_database

    # Cleanup: Drop test database after tests
    await test_client.drop_database("test_blog_api")
    await test_client.close()


@pytest.fixture(scope="session")
async def test_redis():
    """
    Test Redis fixture.
    Uses a separate Redis database for testing.
    """
    test_redis_client = redis.Redis(host='localhost', port=6379, db=1, decode_responses=True)

    # Clear test database
    await test_redis_client.flushdb()

    yield test_redis_client

    # Cleanup
    await test_redis_client.flushdb()
    await test_redis_client.close()


@pytest.fixture
async def client():
    """
    HTTP client fixture for API testing.
    Provides an AsyncClient for making requests to the FastAPI app.
    """
    async with AsyncClient(app=app, base_url="http://testserver") as client:
        yield client


@pytest.fixture
async def auth_headers(client):
    """
    Authentication headers fixture.
    Registers a test user and returns JWT token headers.
    """
    # Register test user
    register_data = {
        "username": "testuser",
        "password": "testpass123"
    }

    await client.post("/users/register", json=register_data)

    # Login to get token
    login_data = {
        "username": "testuser",
        "password": "testpass123"
    }

    response = await client.post("/users/login", json=login_data)
    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
async def sample_blog():
    """
    Sample blog fixture.
    Creates and returns a test blog for use in tests.
    """
    blog = Blog(
        blog_id=1,
        title="Test Blog",
        content="This is a test blog content",
        image=None
    )
    await blog.insert()
    yield blog
    # Cleanup
    await blog.delete()


@pytest.fixture
async def sample_user():
    """
    Sample user fixture.
    Creates and returns a test user for use in tests.
    """
    user = User(
        username="sampleuser",
        password="samplepass123",
        role="user"
    )
    await user.insert()
    yield user
    # Cleanup
    await user.delete()