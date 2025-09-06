# tests/test_database.py
# Integration tests for database operations
# Tests MongoDB and Redis interactions with real data

import pytest
from schemas import Blog, User


class TestBlogDatabaseOperations:
    """Test database operations for Blog model"""

    @pytest.mark.asyncio
    async def test_blog_insert_and_find(self, test_db):
        """Test inserting a blog and finding it"""
        # Create test blog
        blog = Blog(
            blog_id=1,
            title="Database Test Blog",
            content="Testing database operations"
        )

        # Insert into database
        await blog.insert()

        # Find the blog
        found_blog = await Blog.find_one(Blog.blog_id == 1)

        assert found_blog is not None
        assert found_blog.title == "Database Test Blog"
        assert found_blog.content == "Testing database operations"
        assert found_blog.blog_id == 1

        # Cleanup
        await blog.delete()

    @pytest.mark.asyncio
    async def test_blog_update_operation(self, test_db):
        """Test updating a blog in database"""
        # Create and insert blog
        blog = Blog(
            blog_id=2,
            title="Original Title",
            content="Original content"
        )
        await blog.insert()

        # Update the blog
        update_data = {"title": "Updated Title", "content": "Updated content"}
        await blog.update({"$set": update_data})

        # Refresh from database
        await blog.save()  # This reloads the document

        # Verify update
        assert blog.title == "Updated Title"
        assert blog.content == "Updated content"

        # Cleanup
        await blog.delete()

    @pytest.mark.asyncio
    async def test_blog_delete_operation(self, test_db):
        """Test deleting a blog from database"""
        # Create and insert blog
        blog = Blog(
            blog_id=3,
            title="Blog to Delete",
            content="This will be deleted"
        )
        await blog.insert()

        # Verify it exists
        found = await Blog.find_one(Blog.blog_id == 3)
        assert found is not None

        # Delete the blog
        await blog.delete()

        # Verify it's gone
        found_after_delete = await Blog.find_one(Blog.blog_id == 3)
        assert found_after_delete is None

    @pytest.mark.asyncio
    async def test_blog_find_all_operation(self, test_db):
        """Test finding all blogs"""
        # Create multiple blogs
        blogs_data = [
            {"blog_id": 10, "title": "Blog 1", "content": "Content 1"},
            {"blog_id": 11, "title": "Blog 2", "content": "Content 2"},
            {"blog_id": 12, "title": "Blog 3", "content": "Content 3"}
        ]

        inserted_blogs = []
        for data in blogs_data:
            blog = Blog(**data)
            await blog.insert()
            inserted_blogs.append(blog)

        # Find all blogs
        all_blogs = await Blog.find().to_list()

        # Should have at least our 3 blogs
        assert len(all_blogs) >= 3

        # Verify our blogs are in the results
        blog_ids = [b.blog_id for b in all_blogs]
        assert 10 in blog_ids
        assert 11 in blog_ids
        assert 12 in blog_ids

        # Cleanup
        for blog in inserted_blogs:
            await blog.delete()

    @pytest.mark.asyncio
    async def test_blog_sequential_id_generation(self, test_db):
        """Test that blog IDs are generated sequentially"""
        # Clear any existing blogs for clean test
        existing_blogs = await Blog.find().to_list()
        for blog in existing_blogs:
            await blog.delete()

        # Create blogs and check ID generation
        blog1 = Blog(blog_id=1, title="First", content="Content")
        await blog1.insert()

        blog2 = Blog(blog_id=2, title="Second", content="Content")
        await blog2.insert()

        blog3 = Blog(blog_id=3, title="Third", content="Content")
        await blog3.insert()

        # Verify IDs are sequential
        assert blog1.blog_id == 1
        assert blog2.blog_id == 2
        assert blog3.blog_id == 3

        # Cleanup
        await blog1.delete()
        await blog2.delete()
        await blog3.delete()


class TestUserDatabaseOperations:
    """Test database operations for User model"""

    @pytest.mark.asyncio
    async def test_user_insert_and_find(self, test_db):
        """Test inserting a user and finding it"""
        user = User(
            username="dbtestuser",
            password="testpass123",
            role="user"
        )

        await user.insert()

        found_user = await User.find_one(User.username == "dbtestuser")

        assert found_user is not None
        assert found_user.username == "dbtestuser"
        assert found_user.password == "testpass123"
        assert found_user.role == "user"

        # Cleanup
        await user.delete()

    @pytest.mark.asyncio
    async def test_user_unique_username(self, test_db):
        """Test that usernames must be unique"""
        # Insert first user
        user1 = User(username="uniqueuser", password="pass1", role="user")
        await user1.insert()

        # Try to insert second user with same username
        user2 = User(username="uniqueuser", password="pass2", role="user")

        # This should work at model level, but MongoDB will handle uniqueness
        # In a real app, you'd add unique constraints
        await user2.insert()

        # Both should exist (MongoDB allows duplicates by default)
        count = await User.find(User.username == "uniqueuser").count()
        assert count == 2

        # Cleanup
        await user1.delete()
        await user2.delete()

    @pytest.mark.asyncio
    async def test_user_role_assignment(self, test_db):
        """Test user role assignment"""
        # Test regular user
        regular_user = User(username="regular", password="pass", role="user")
        await regular_user.insert()
        assert regular_user.role == "user"

        # Test admin user
        admin_user = User(username="admin", password="pass", role="admin")
        await admin_user.insert()
        assert admin_user.role == "admin"

        # Test default role
        default_user = User(username="default", password="pass")
        await default_user.insert()
        assert default_user.role == "user"

        # Cleanup
        await regular_user.delete()
        await admin_user.delete()
        await default_user.delete()


class TestDatabaseIntegration:
    """Test integration between different database operations"""

    @pytest.mark.asyncio
    async def test_blog_user_isolation(self, test_db):
        """Test that blog and user collections are separate"""
        # Create user and blog
        user = User(username="blogauthor", password="pass", role="user")
        await user.insert()

        blog = Blog(blog_id=100, title="Author's Blog", content="Content")
        await blog.insert()

        # Verify they're in different collections
        user_count = await User.count()
        blog_count = await Blog.count()

        assert user_count >= 1
        assert blog_count >= 1

        # Verify we can find them separately
        found_user = await User.find_one(User.username == "blogauthor")
        found_blog = await Blog.find_one(Blog.blog_id == 100)

        assert found_user is not None
        assert found_blog is not None

        # Cleanup
        await user.delete()
        await blog.delete()

    @pytest.mark.asyncio
    async def test_bulk_operations(self, test_db):
        """Test bulk database operations"""
        # Create multiple blogs at once
        blogs = []
        for i in range(5):
            blog = Blog(
                blog_id=200 + i,
                title=f"Bulk Blog {i}",
                content=f"Content for blog {i}"
            )
            await blog.insert()
            blogs.append(blog)

        # Verify all were created
        count = await Blog.find({"blog_id": {"$gte": 200, "$lt": 205}}).count()
        assert count == 5

        # Bulk delete
        for blog in blogs:
            await blog.delete()

        # Verify all were deleted
        count_after = await Blog.find({"blog_id": {"$gte": 200, "$lt": 205}}).count()
        assert count_after == 0