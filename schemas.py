# schemas.py - Data models and validation schemas
# Defines Pydantic models for API requests/responses and MongoDB documents

from pydantic import BaseModel, field_validator, ConfigDict, Field
from typing import Optional
from beanie import Document
import pymongo

class User(Document):
    """
    User document model for MongoDB for blogAPI

    Represents a user in the system with authentication details.
    First registered user automatically becomes admin.
    """
    username: str
    password: str  # In production, always hash passwords!
    role: str = "user"  # "user" or "admin" - determines permissions

    class Settings:
        name = "users"  # MongoDB collection name

class Blog(Document):
    """
    Blog document model for MongoDB

    Represents a blog post with optional image attachment.
    Uses sequential blog_id for user-friendly identification.
    """
    blog_id: Optional[int] = None  # Sequential ID for easy reference
    title: str
    content: str
    image: Optional[str] = None  # Path to uploaded image file

    @field_validator("title","content")
    @classmethod
    def validate(cls, v) -> str:
        if not v or not v.strip():
            raise ValueError("fields cannot be empty")
        return v.strip()


    class Settings:
        name = "blogs"
        use_state_management = True
        validate_on_save = True
        bson_encoders = {int: lambda x: int(x)}  # Ensure int is serialized correctly
        indexes = [
            [("blog_id", pymongo.ASCENDING)],  # Index on blog_id for fast lookups
            # Text index for search functionality
            [
                ("title", pymongo.TEXT),
                ("content", pymongo.TEXT),
            ]
        ]

    model_config = ConfigDict(populate_by_name=True)

class CreateBlog(BaseModel):
    title: str
    content: str
    image: Optional[str] = None

    @field_validator("title","content")
    @classmethod
    def validate(cls, v) -> str:
        if not v or not v.strip():
            raise ValueError("fields cannot be empty")
        return v.strip()


class UpdateBlog(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    image: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str
