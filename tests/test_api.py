# tests/test_api.py
# API endpoint tests using HTTP client
# Tests actual API endpoints with real HTTP requests

import pytest
from io import BytesIO


class TestBlogAPIEndpoints:
    """Test all blog-related API endpoints"""

    @pytest.mark.asyncio
    async def test_get_all_blogs_empty(self, client):
        """Test getting all blogs when database is empty"""
        response = await client.get("/blogs")

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0

    @pytest.mark.asyncio
    async def test_create_blog_success(self, client, auth_headers):
        """Test successful blog creation"""
        blog_data = {
            "title": "API Test Blog",
            "content": "Testing API endpoints"
        }

        response = await client.post("/blogs", json=blog_data, headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "API Test Blog"
        assert data["content"] == "Testing API endpoints"
        assert data["blog_id"] == 1
        assert "_id" in data

    @pytest.mark.asyncio
    async def test_create_blog_unauthorized(self, client):
        """Test blog creation without authentication"""
        blog_data = {
            "title": "Unauthorized Blog",
            "content": "Should fail"
        }

        response = await client.post("/blogs", json=blog_data)

        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_get_blog_by_id(self, client, auth_headers):
        """Test getting a specific blog by ID"""
        # First create a blog
        blog_data = {
            "title": "Blog for ID test",
            "content": "Testing get by ID"
        }

        create_response = await client.post("/blogs", json=blog_data, headers=auth_headers)
        created_blog = create_response.json()
        blog_id = created_blog["blog_id"]

        # Now get it by ID
        response = await client.get(f"/blogs/{blog_id}", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["blog_id"] == blog_id
        assert data["title"] == "Blog for ID test"

    @pytest.mark.asyncio
    async def test_get_blog_not_found(self, client, auth_headers):
        """Test getting a non-existent blog"""
        response = await client.get("/blogs/99999", headers=auth_headers)

        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_update_blog_success(self, client, auth_headers):
        """Test successful blog update"""
        # Create blog first
        blog_data = {
            "title": "Original Title",
            "content": "Original content"
        }

        create_response = await client.post("/blogs", json=blog_data, headers=auth_headers)
        created_blog = create_response.json()
        blog_id = created_blog["blog_id"]

        # Update the blog
        update_data = {
            "title": "Updated Title",
            "content": "Updated content"
        }

        response = await client.patch(f"/blogs/{blog_id}", json=update_data, headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["content"] == "Updated content"

    @pytest.mark.asyncio
    async def test_update_blog_partial(self, client, auth_headers):
        """Test partial blog update (only title)"""
        # Create blog first
        blog_data = {
            "title": "Original Title",
            "content": "Original content"
        }

        create_response = await client.post("/blogs", json=blog_data, headers=auth_headers)
        created_blog = create_response.json()
        blog_id = created_blog["blog_id"]

        # Update only title
        update_data = {"title": "New Title Only"}

        response = await client.patch(f"/blogs/{blog_id}", json=update_data, headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "New Title Only"
        assert data["content"] == "Original content"  # Should remain unchanged

    @pytest.mark.asyncio
    async def test_delete_blog_success(self, client, auth_headers):
        """Test successful blog deletion"""
        # Create blog first
        blog_data = {
            "title": "Blog to Delete",
            "content": "This will be deleted"
        }

        create_response = await client.post("/blogs", json=blog_data, headers=auth_headers)
        created_blog = create_response.json()
        blog_id = created_blog["blog_id"]

        # Delete the blog
        response = await client.delete(f"/blogs/{blog_id}", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "deleted" in data["message"].lower()

        # Verify it's gone
        get_response = await client.get(f"/blogs/{blog_id}", headers=auth_headers)
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_search_blogs(self, client, auth_headers):
        """Test blog search functionality"""
        # Create multiple blogs
        blogs_data = [
            {"title": "Python Tutorial", "content": "Learn Python"},
            {"title": "JavaScript Guide", "content": "Learn JS"},
            {"title": "Python Advanced", "content": "Advanced Python"}
        ]

        for blog_data in blogs_data:
            await client.post("/blogs", json=blog_data, headers=auth_headers)

        # Search for "Python"
        response = await client.get("/blogs/search?q=python", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 2  # Should find at least 2 Python-related blogs

        # Verify search results contain "Python"
        for blog in data:
            assert "python" in blog["title"].lower() or "python" in blog["content"].lower()

    @pytest.mark.asyncio
    async def test_create_blog_with_image(self, client, auth_headers):
        """Test creating blog with image upload"""
        # Create a fake image file
        image_content = b"fake image content"
        image_file = BytesIO(image_content)
        image_file.name = "test_image.jpg"

        # Create blog with image
        response = await client.post(
            "/blogs",
            data={
                "title": "Blog with Image",
                "content": "This blog has an image"
            },
            files={"image": ("test_image.jpg", image_file, "image/jpeg")},
            headers=auth_headers
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Blog with Image"
        assert data["image"] is not None
        assert "uploads" in data["image"]


class TestUserAPIEndpoints:
    """Test user-related API endpoints"""

    @pytest.mark.asyncio
    async def test_user_registration(self, client):
        """Test user registration"""
        user_data = {
            "username": "newuser",
            "password": "securepass123"
        }

        response = await client.post("/users/register", json=user_data)

        assert response.status_code == 200
        data = response.json()
        assert "User registered" in data["message"]

    @pytest.mark.asyncio
    async def test_user_login_success(self, client):
        """Test successful user login"""
        # First register
        user_data = {
            "username": "loginuser",
            "password": "loginpass123"
        }

        await client.post("/users/register", json=user_data)

        # Then login
        login_data = {
            "username": "loginuser",
            "password": "loginpass123"
        }

        response = await client.post("/users/login", json=login_data)

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_user_login_invalid_credentials(self, client):
        """Test login with invalid credentials"""
        login_data = {
            "username": "nonexistent",
            "password": "wrongpass"
        }

        response = await client.post("/users/login", json=login_data)

        assert response.status_code == 401
        data = response.json()
        assert "invalid credentials" in data["detail"].lower()

    @pytest.mark.asyncio
    async def test_get_current_user(self, client, auth_headers):
        """Test getting current user info"""
        response = await client.get("/users/me", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert "username" in data
        assert "role" in data


class TestSystemEndpoints:
    """Test system/health endpoints"""

    @pytest.mark.asyncio
    async def test_welcome_endpoint(self, client):
        """Test welcome endpoint"""
        response = await client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data

    @pytest.mark.asyncio
    async def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = await client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "total_blogs" in data


class TestErrorHandling:
    """Test error handling scenarios"""

    @pytest.mark.asyncio
    async def test_validation_error_handling(self, client, auth_headers):
        """Test validation error responses"""
        # Try to create blog with empty title
        invalid_data = {
            "title": "",  # Invalid
            "content": "Valid content"
        }

        response = await client.post("/blogs", json=invalid_data, headers=auth_headers)

        assert response.status_code == 422  # Validation error

    @pytest.mark.asyncio
    async def test_method_not_allowed(self, client):
        """Test method not allowed error"""
        response = await client.patch("/blogs")  # PATCH without ID

        assert response.status_code == 405  # Method not allowed

    @pytest.mark.asyncio
    async def test_invalid_json(self, client, auth_headers):
        """Test invalid JSON handling"""
        response = await client.post(
            "/blogs",
            content="invalid json",
            headers={**auth_headers, "Content-Type": "application/json"}
        )

        assert response.status_code == 422  # Validation error