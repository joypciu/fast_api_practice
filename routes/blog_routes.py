
# routes/blog_routes.py
from bson import ObjectId
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from schemas import Blog, UpdateBlog, CreateBlog
from typing import List
import os
from routes.user_route import get_current_user
from database import redis_client
import json


# Create a router for blog-related endpoints
# All blog routes require authentication via JWT tokens
router = APIRouter(
    prefix="/blogs",  # All routes will start with /blogs
    tags=["blogs"],   # For API documentation grouping
    dependencies=[Depends(get_current_user)]  # Require authentication for all routes
)

# Utility: Generate sequential ID for blogs
# Finds the highest existing blog_id and increments it
async def get_next_id() -> int:
    last = await Blog.find_one(sort=[("blog_id", -1)])
    if last and last.blog_id is not None:
        return last.blog_id + 1
    else:
        return 1  # Start with 1 if no blogs exist

@router.post("/", response_model=Blog)
async def create_blog(
    title: str = Form(...),
    content: str = Form(...),
    image: UploadFile = File(None),
    user: dict = Depends(get_current_user)
):
    new_id = await get_next_id()
    image_path = None
    if image:
        os.makedirs("uploads", exist_ok=True)
        image_path = f"uploads/{new_id}_{image.filename}"
        with open(image_path, "wb") as f:
            f.write(await image.read())
    new_blog = Blog(
        blog_id=new_id,
        title=title,
        content=content,
        image=image_path
    )
    await new_blog.insert()
    # Invalidate caches
    await redis_client.delete("blogs:list")
    # Clear all search caches (pattern: blogs:search:*)
    search_keys = await redis_client.keys("blogs:search:*")
    if search_keys:
        await redis_client.delete(*search_keys)
    return new_blog

@router.get("/", response_model=List[Blog])
async def get_all_blogs():
    """
    Get all blog posts with caching
    Returns cached results if available, otherwise fetches from database
    """
    # Check cache first
    cached_blogs = await redis_client.get("blogs:list")
    if cached_blogs:
        return json.loads(cached_blogs)

    # Fetch from DB
    blogs = await Blog.find().to_list()
    blogs_dict = [blog.model_dump() for blog in blogs]

    # Convert ObjectId to string for JSON serialization
    for blog in blogs_dict:
        if 'id' in blog:
            blog['id'] = str(blog['id'])

    # Cache for 5 minutes
    await redis_client.setex("blogs:list", 300, json.dumps(blogs_dict))

    return blogs

@router.get("/search", response_model=List[Blog])
async def search_blogs(q: str):
    """
    Search blogs by title or content using text search
    Uses MongoDB text index for efficient searching
    Query parameter: q (search term)
    """
    if not q or not q.strip():
        # Return all blogs if no search term
        return await get_all_blogs()

    # Create cache key for this search
    cache_key = f"blogs:search:{q.lower()}"

    # Check cache first
    cached_results = await redis_client.get(cache_key)
    if cached_results:
        return json.loads(cached_results)

    # Use MongoDB text search for better performance
    # This utilizes the text index we created
    blogs = await Blog.find(
        {"$text": {"$search": q.strip()}}
    ).to_list()

    blogs_dict = [blog.model_dump() for blog in blogs]

    # Convert ObjectId to string for JSON serialization
    for blog in blogs_dict:
        if 'id' in blog:
            blog['id'] = str(blog['id'])

    # Cache search results for 2 minutes (shorter than main list)
    await redis_client.setex(cache_key, 120, json.dumps(blogs_dict))

    return blogs

@router.get("/{blog_id}", response_model=Blog)
async def get_blog_by_id(blog_id: int):
    blog = await Blog.find_one({"blog_id": blog_id})
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")
    return blog

@router.patch("/{blog_id}", response_model=Blog)
async def update_blog(blog_id: int, update_data: UpdateBlog, user: dict = Depends(get_current_user)):
    blog = await Blog.find_one({"blog_id": blog_id})
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    update_dict = update_data.model_dump(exclude_unset=True)
    await blog.update({"$set": update_dict})
    await blog.save()
    # Invalidate caches
    await redis_client.delete("blogs:list")
    # Clear all search caches
    search_keys = await redis_client.keys("blogs:search:*")
    if search_keys:
        await redis_client.delete(*search_keys)
    return blog

@router.delete("/{blog_id}")
async def delete_blog(blog_id: int, user: dict = Depends(get_current_user)):
    blog = await Blog.find_one({"blog_id": blog_id})
    if not blog:
        raise HTTPException(status_code=404, detail="Blog not found")

    await blog.delete()
    # Invalidate caches
    await redis_client.delete("blogs:list")
    # Clear all search caches
    search_keys = await redis_client.keys("blogs:search:*")
    if search_keys:
        await redis_client.delete(*search_keys)
    return {"message": f"Blog with id {blog_id} deleted"}