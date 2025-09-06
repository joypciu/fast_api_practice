# tests/test_e2e.py
# API Integration tests (not traditional E2E with UI)
# Tests complete API workflows and integration scenarios

import pytest
import asyncio
from httpx import AsyncClient
from schemas import Blog, User


class TestAPIWorkflows:
    """Complete API workflow tests"""

    @pytest.mark.asyncio
    async def test_complete_user_blog_workflow(self, client):
        """Test complete workflow: register -> login -> create blog -> read -> update -> delete"""
        # 1. Register user
        register_data = {
            "username": "workflowuser",
            "password": "workflowpass123"
        }

        register_response = await client.post("/users/register", json=register_data)
        assert register_response.status_code == 200

        # 2. Login to get token
        login_response = await client.post("/users/login", json=register_data)
        assert login_response.status_code == 200

        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # 3. Create a blog
        blog_data = {
            "title": "Workflow Test Blog",
            "content": "Testing complete API workflow"
        }

        create_response = await client.post("/blogs", json=blog_data, headers=headers)
        assert create_response.status_code == 200

        created_blog = create_response.json()
        blog_id = created_blog["blog_id"]

        # 4. Read the blog
        read_response = await client.get(f"/blogs/{blog_id}", headers=headers)
        assert read_response.status_code == 200
        assert read_response.json()["title"] == "Workflow Test Blog"

        # 5. Update the blog
        update_data = {
            "title": "Updated Workflow Blog",
            "content": "Updated content"
        }

        update_response = await client.patch(f"/blogs/{blog_id}", json=update_data, headers=headers)
        assert update_response.status_code == 200
        assert update_response.json()["title"] == "Updated Workflow Blog"

        # 6. Search for the blog
        search_response = await client.get("/blogs/search?q=workflow", headers=headers)
        assert search_response.status_code == 200
        search_results = search_response.json()
        assert len(search_results) >= 1

        # 7. Delete the blog
        delete_response = await client.delete(f"/blogs/{blog_id}", headers=headers)
        assert delete_response.status_code == 200

        # 8. Verify deletion
        verify_response = await client.get(f"/blogs/{blog_id}", headers=headers)
        assert verify_response.status_code == 404

    @pytest.mark.asyncio
    async def test_unauthorized_access_prevention(self, client):
        """Test that unauthorized users cannot access protected endpoints"""
        # Try to access protected endpoints without authentication
        endpoints = [
            "/blogs",
            "/blogs/1",
            "/users/me"
        ]

        for endpoint in endpoints:
            response = await client.get(endpoint)
            assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_admin_user_creation(self, client):
        """Test that first user becomes admin automatically"""
        # Clear any existing users for clean test
        # Note: In real scenario, this would be handled by the test database isolation

        # Register first user (should become admin)
        first_user_data = {
            "username": "firstadmin",
            "password": "adminpass123"
        }

        register_response = await client.post("/users/register", json=first_user_data)
        assert register_response.status_code == 200
        assert "admin" in register_response.json()["message"].lower()

        # Login and check role
        login_response = await client.post("/users/login", json=first_user_data)
        assert login_response.status_code == 200

        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Check user info
        me_response = await client.get("/users/me", headers=headers)
        assert me_response.status_code == 200
        user_info = me_response.json()
        assert user_info["role"] == "admin"

    @pytest.mark.asyncio
    async def test_regular_user_creation(self, client):
        """Test that subsequent users become regular users"""
        # Register second user (should be regular user)
        second_user_data = {
            "username": "regularuser",
            "password": "regularpass123"
        }

        register_response = await client.post("/users/register", json=second_user_data)
        assert register_response.status_code == 200
        assert "user" in register_response.json()["message"].lower()

        # Login and check role
        login_response = await client.post("/users/login", json=second_user_data)
        assert login_response.status_code == 200

        token = login_response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}

        # Check user info
        me_response = await client.get("/users/me", headers=headers)
        assert me_response.status_code == 200
        user_info = me_response.json()
        assert user_info["role"] == "user"


class TestDataConsistency:
    """Test data consistency across operations"""

    @pytest.mark.asyncio
    async def test_blog_id_sequential_generation(self, client, auth_headers):
        """Test that blog IDs are generated sequentially"""
        # Create multiple blogs and verify ID sequence
        created_blogs = []

        for i in range(3):
            blog_data = {
                "title": f"Sequential Blog {i+1}",
                "content": f"Content for blog {i+1}"
            }

            response = await client.post("/blogs", json=blog_data, headers=auth_headers)
            assert response.status_code == 200

            blog = response.json()
            created_blogs.append(blog)

        # Verify IDs are sequential
        ids = [blog["blog_id"] for blog in created_blogs]
        assert ids[0] + 1 == ids[1]
        assert ids[1] + 1 == ids[2]

        # Cleanup
        for blog in created_blogs:
            await client.delete(f"/blogs/{blog['blog_id']}", headers=auth_headers)

    @pytest.mark.asyncio
    async def test_cache_consistency(self, client, auth_headers):
        """Test that cache is properly invalidated"""
        # Create a blog
        blog_data = {
            "title": "Cache Test Blog",
            "content": "Testing cache consistency"
        }

        create_response = await client.post("/blogs", json=blog_data, headers=auth_headers)
        assert create_response.status_code == 200

        created_blog = create_response.json()
        blog_id = created_blog["blog_id"]

        # Get all blogs (should include the new blog)
        list_response = await client.get("/blogs", headers=auth_headers)
        assert list_response.status_code == 200
        blogs = list_response.json()
        assert len(blogs) >= 1

        # Verify our blog is in the list
        blog_titles = [blog["title"] for blog in blogs]
        assert "Cache Test Blog" in blog_titles

        # Delete the blog
        delete_response = await client.delete(f"/blogs/{blog_id}", headers=auth_headers)
        assert delete_response.status_code == 200

        # Get all blogs again (should not include the deleted blog)
        list_response_after = await client.get("/blogs", headers=auth_headers)
        assert list_response_after.status_code == 200
        blogs_after = list_response_after.json()

        # Verify our blog is no longer in the list
        blog_titles_after = [blog["title"] for blog in blogs_after]
        assert "Cache Test Blog" not in blog_titles_after


class TestErrorScenarios:
    """Test various error scenarios and edge cases"""

    @pytest.mark.asyncio
    async def test_duplicate_username_registration(self, client):
        """Test registration with duplicate username"""
        user_data = {
            "username": "duplicateuser",
            "password": "password123"
        }

        # Register first time
        first_response = await client.post("/users/register", json=user_data)
        assert first_response.status_code == 200

        # Try to register again with same username
        second_response = await client.post("/users/register", json=user_data)
        assert second_response.status_code == 400
        assert "already exists" in second_response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_invalid_login_credentials(self, client):
        """Test login with invalid credentials"""
        login_data = {
            "username": "nonexistent",
            "password": "wrongpassword"
        }

        response = await client.post("/users/login", json=login_data)
        assert response.status_code == 401
        assert "invalid credentials" in response.json()["detail"].lower()

    @pytest.mark.asyncio
    async def test_validation_errors(self, client, auth_headers):
        """Test input validation errors"""
        # Test empty title
        invalid_blog = {
            "title": "",  # Invalid
            "content": "Valid content"
        }

        response = await client.post("/blogs", json=invalid_blog, headers=auth_headers)
        assert response.status_code == 422  # Validation error

        # Test empty content
        invalid_blog2 = {
            "title": "Valid title",
            "content": ""  # Invalid
        }

        response2 = await client.post("/blogs", json=invalid_blog2, headers=auth_headers)
        assert response2.status_code == 422  # Validation error


class TestPerformance:
    """Performance-focused tests"""

    @pytest.mark.asyncio
    async def test_api_response_times(self, client, auth_headers):
        """Test that API responses are reasonably fast"""
        import time

        # Test blog creation time
        blog_data = {
            "title": "Performance Test Blog",
            "content": "Testing response times"
        }

        start_time = time.time()
        response = await client.post("/blogs", json=blog_data, headers=auth_headers)
        end_time = time.time()

        assert response.status_code == 200
        response_time = end_time - start_time
        assert response_time < 1.0  # Should respond within 1 second

        # Cleanup
        created_blog = response.json()
        await client.delete(f"/blogs/{created_blog['blog_id']}", headers=auth_headers)

    @pytest.mark.asyncio
    async def test_concurrent_requests(self, client, auth_headers):
        """Test handling multiple concurrent requests"""
        import asyncio

        async def create_blog_task(task_id):
            blog_data = {
                "title": f"Concurrent Blog {task_id}",
                "content": f"Content for concurrent blog {task_id}"
            }
            response = await client.post("/blogs", json=blog_data, headers=auth_headers)
            return response

        # Create multiple blogs concurrently
        tasks = [create_blog_task(i) for i in range(5)]
        responses = await asyncio.gather(*tasks)

        # Verify all requests succeeded
        for response in responses:
            assert response.status_code == 200

        # Verify all blogs were created
        list_response = await client.get("/blogs", headers=auth_headers)
        blogs = list_response.json()

        concurrent_titles = [blog for blog in blogs if "Concurrent Blog" in blog["title"]]
        assert len(concurrent_titles) >= 5

        # Cleanup - delete all concurrent blogs
        for blog in concurrent_titles:
            await client.delete(f"/blogs/{blog['blog_id']}", headers=auth_headers)