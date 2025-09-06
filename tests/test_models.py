# tests/test_models.py
# Unit tests for data models and validation
# Tests Pydantic models, field validation, and business logic

import pytest
from pydantic import ValidationError
from schemas import Blog, User, CreateBlog, UpdateBlog, LoginRequest


class TestBlogModel:
    """Test cases for Blog model validation and behavior"""

    def test_blog_creation_valid(self):
        """Test creating a blog with valid data"""
        blog = Blog(
            blog_id=1,
            title="Valid Title",
            content="Valid content for the blog"
        )

        assert blog.blog_id == 1
        assert blog.title == "Valid Title"
        assert blog.content == "Valid content for the blog"
        assert blog.image is None

    def test_blog_creation_with_image(self):
        """Test creating a blog with an image path"""
        blog = Blog(
            blog_id=2,
            title="Blog with Image",
            content="Content here",
            image="/uploads/image.jpg"
        )

        assert blog.image == "/uploads/image.jpg"

    def test_blog_title_validation_empty(self):
        """Test that empty title raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            Blog(
                blog_id=1,
                title="",  # Empty title
                content="Valid content"
            )

        assert "Field cannot be empty" in str(exc_info.value)

    def test_blog_title_validation_whitespace(self):
        """Test that whitespace-only title raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            Blog(
                blog_id=1,
                title="   ",  # Only whitespace
                content="Valid content"
            )

        assert "Field cannot be empty" in str(exc_info.value)

    def test_blog_content_validation_empty(self):
        """Test that empty content raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            Blog(
                blog_id=1,
                title="Valid Title",
                content=""  # Empty content
            )

        assert "Field cannot be empty" in str(exc_info.value)

    def test_blog_title_stripping(self):
        """Test that title whitespace is stripped"""
        blog = Blog(
            blog_id=1,
            title="  My Blog Title  ",
            content="Content"
        )

        assert blog.title == "My Blog Title"

    def test_blog_content_stripping(self):
        """Test that content whitespace is stripped"""
        blog = Blog(
            blog_id=1,
            title="Title",
            content="  My content  "
        )

        assert blog.content == "My content"


class TestUserModel:
    """Test cases for User model"""

    def test_user_creation_valid(self):
        """Test creating a user with valid data"""
        user = User(
            username="testuser",
            password="securepass123",
            role="user"
        )

        assert user.username == "testuser"
        assert user.password == "securepass123"
        assert user.role == "user"

    def test_user_default_role(self):
        """Test that default role is 'user'"""
        user = User(
            username="testuser",
            password="pass123"
        )

        assert user.role == "user"

    def test_user_admin_role(self):
        """Test setting admin role"""
        user = User(
            username="admin",
            password="adminpass",
            role="admin"
        )

        assert user.role == "admin"


class TestCreateBlogModel:
    """Test cases for CreateBlog request model"""

    def test_create_blog_valid(self):
        """Test CreateBlog with valid data"""
        create_data = CreateBlog(
            title="New Blog",
            content="Blog content"
        )

        assert create_data.title == "New Blog"
        assert create_data.content == "Blog content"
        assert create_data.image is None

    def test_create_blog_with_image(self):
        """Test CreateBlog with image"""
        create_data = CreateBlog(
            title="Blog with Image",
            content="Content",
            image="/path/to/image.jpg"
        )

        assert create_data.image == "/path/to/image.jpg"

    def test_create_blog_validation(self):
        """Test CreateBlog validation"""
        with pytest.raises(ValidationError):
            CreateBlog(
                title="",  # Invalid
                content="Valid content"
            )


class TestUpdateBlogModel:
    """Test cases for UpdateBlog request model"""

    def test_update_blog_partial(self):
        """Test partial update with only title"""
        update_data = UpdateBlog(title="New Title")

        assert update_data.title == "New Title"
        assert update_data.content is None
        assert update_data.image is None

    def test_update_blog_full(self):
        """Test full update"""
        update_data = UpdateBlog(
            title="Updated Title",
            content="Updated content",
            image="/new/image.jpg"
        )

        assert update_data.title == "Updated Title"
        assert update_data.content == "Updated content"
        assert update_data.image == "/new/image.jpg"

    def test_update_blog_empty_allowed(self):
        """Test that empty UpdateBlog is allowed (no changes)"""
        update_data = UpdateBlog()

        assert update_data.title is None
        assert update_data.content is None
        assert update_data.image is None


class TestLoginRequestModel:
    """Test cases for LoginRequest model"""

    def test_login_request_valid(self):
        """Test valid login request"""
        login = LoginRequest(
            username="user123",
            password="pass123"
        )

        assert login.username == "user123"
        assert login.password == "pass123"

    def test_login_request_validation(self):
        """Test login request validation"""
        # Should work with any non-empty strings
        login = LoginRequest(
            username="a",
            password="b"
        )

        assert login.username == "a"
        assert login.password == "b"


class TestModelIntegration:
    """Integration tests for model interactions"""

    def test_blog_user_relationship_concept(self):
        """Test conceptual relationship between models"""
        # This is more of a documentation test showing how models relate
        user = User(username="author", password="pass", role="user")

        blog = Blog(
            blog_id=1,
            title="Author's Blog",
            content="Content by author"
        )

        # In a real app, you might link blog to author
        # blog.author_id = user.id

        assert user.username == "author"
        assert blog.title == "Author's Blog"

    def test_model_data_consistency(self):
        """Test that models maintain data consistency"""
        # Create related data
        user = User(username="test", password="pass", role="user")
        blog = Blog(blog_id=1, title="Test", content="Content")

        # Ensure all required fields are present
        assert user.username
        assert user.password
        assert user.role
        assert blog.blog_id
        assert blog.title
        assert blog.content