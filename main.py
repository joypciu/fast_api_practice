# main.py - Main FastAPI application entry point
# This file sets up the FastAPI app and includes all route modules

from fastapi import FastAPI
from database import lifespan
from routes.blog_routes import router as blog_router
from routes.user_route import router as user_router

# Create FastAPI application instance
# The lifespan parameter manages startup and shutdown events
app = FastAPI(
    title="Blog API",
    description="A complete blog API with authentication, file uploads, and caching",
    version="1.0.0",
    lifespan=lifespan
)

# Include route modules
# blog_router handles all /blogs endpoints (CRUD operations)
app.include_router(blog_router)

# user_router handles authentication endpoints (/users)
app.include_router(user_router)


@app.get("/")
async def home():
    """
    Welcome endpoint with API information and available endpoints
    """
    return {
        "message": "Welcome to Blog API v2.0!",
        "features": ["Authentication", "File Uploads", "Caching", "Search"],
        "docs": "/docs",
        "endpoints": {
            "authentication": {
                "register": "POST /users/register",
                "login": "POST /users/login",
                "current_user": "GET /users/me"
            },
            "blogs": {
                "create": "POST /blogs",
                "list_all": "GET /blogs",
                "search": "GET /blogs/search?q=search_term",
                "get_by_id": "GET /blogs/{blog_id}",
                "update": "PATCH /blogs/{blog_id}",
                "delete": "DELETE /blogs/{blog_id}"
            },
            "system": {
                "health": "GET /health",
                "docs": "GET /docs"
            }
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}