import os
import redis.asyncio as redis
from pymongo import AsyncMongoClient
from pymongo.server_api import ServerApi
from beanie import init_beanie
from schemas import Blog, User
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from fastapi import FastAPI

# Load environment variables from .env file
# This allows configuration without hardcoding sensitive data
load_dotenv()

# MongoDB Configuration
# Connect to MongoDB using connection string from environment
# ServerApi("1") ensures compatibility with MongoDB Atlas
MONGO_URI = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
client = AsyncMongoClient(MONGO_URI, server_api=ServerApi("1"))
db = client.blog_api

# Redis Configuration
# Redis is used for caching frequently accessed data like blog lists
# Connect using URL from environment for flexibility
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
redis_client = redis.from_url(REDIS_URL, decode_responses=True)

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager for FastAPI

    This context manager handles:
    - Startup: Initialize Beanie ODM with our data models
    - Shutdown: Close database connections cleanly
    """
    # Startup: Initialize Beanie with our Blog and User models
    await init_beanie(database=db, document_models=[Blog, User])
    yield
    # Shutdown: Close MongoDB connection to free resources
    await client.close()