# 🚀 Complete Blog API with FastAPI, MongoDB & Redis

A production-ready blog API built with modern Python technologies. Perfect for beginners learning web development and industry-standard practices.

## 📋 Table of Contents

- [What is This Project?](#what-is-this-project)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Quick Start](#quick-start)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Usage Examples](#usage-examples)
- [Troubleshooting](#troubleshooting)
- [Learning Guide](#learning-guide)

## 🤔 What is This Project?

This is a **complete blog API** that allows you to:

- ✅ Create, read, update, and delete blog posts
- ✅ Upload images with your blog posts
- ✅ Search blogs by title or content
- ✅ User authentication with JWT tokens
- ✅ Role-based access (admin/user)
- ✅ Fast performance with Redis caching
- ✅ Production-ready with Docker

**Perfect for learning:**

- REST API development
- Database design with MongoDB
- Authentication & security
- Caching strategies
- Docker containerization

## 🛠️ Tech Stack

### **Core Technologies**

- **FastAPI** - Modern Python web framework (like Express.js for Python)
- **MongoDB** - NoSQL database for flexible data storage
- **Redis** - In-memory database for caching
- **Beanie ODM** - Object-Document Mapper for MongoDB

### **Supporting Technologies**

- **Pydantic** - Data validation and serialization
- **JWT** - JSON Web Tokens for authentication
- **Docker** - Containerization for easy deployment
- **Python Multipart** - File upload handling
- **Nginx** - Reverse proxy for production deployment

## ✨ Features

### **🔐 Authentication & Security**

- User registration and login
- JWT token-based authentication with blacklist logout
- Role-based access control (admin/user)
- Password security (ready for hashing)
- Secure token invalidation on logout

### **📝 Blog Management**

- Create blogs with image uploads
- Read all blogs or search by content
- Update existing blogs
- Delete blogs (authenticated users only)
- Automatic ID generation

### **🚀 Performance**

- Redis caching for fast responses
- Database indexing for quick searches
- Optimized queries with MongoDB text search
- Automatic cache invalidation

### **🛡️ Production Ready**

- Docker containerization
- Environment configuration
- Error handling and validation
- API documentation with Swagger UI
- Nginx reverse proxy with security headers and rate limiting

## 🚀 Quick Start

### **Prerequisites**

- Python 3.8+ installed
- Docker and Docker Compose (optional but recommended)
- Basic understanding of Python and APIs

### **Option 1: Docker (Recommended)**

```bash
# 1. Clone or download the project
# 2. Navigate to project directory
cd blog-api-project

# 3. Copy environment file and configure
cp .env.example .env
# Edit .env with your settings

# 4. Start all services
docker-compose up --build

# 5. Open your browser
# API: http://localhost
# Docs: http://localhost/docs
```

### **Option 2: Local Development**

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start MongoDB (install locally or use Docker)
docker run -d -p 27017:27017 --name mongodb mongo:8.0

# 3. Start Redis (optional for caching)
docker run -d -p 6379:6379 --name redis redis:7-alpine

# 4. Run the application
uvicorn main:app --reload

# 5. Open browser to http://localhost:8000/docs
```

## 📁 Project Structure

```
blog-api-project/
├── main.py              # 🚀 Main FastAPI application
├── database.py          # 🗄️ Database connections (MongoDB + Redis)
├── schemas.py           # 📋 Data models and validation
├── requirements.txt     # 📦 Python dependencies
├── docker-compose.yml   # 🐳 Multi-service setup
├── Dockerfile          # 🐳 Container configuration
├── nginx.conf          # 🌐 Nginx reverse proxy configuration
├── .env.example        # 🔐 Environment variables template
├── .gitignore          # 🚫 Files to ignore in Git
├── README.md           # 📖 This documentation
└── routes/             # 🛣️ API route handlers
    ├── blog_routes.py  # 📝 Blog CRUD operations
    └── user_route.py   # 👤 User authentication
```

### **File Explanations**

| File          | Purpose                 | Key Concepts                            |
| ------------- | ----------------------- | --------------------------------------- |
| `main.py`     | Application entry point | FastAPI app, routing, middleware        |
| `database.py` | Data layer              | MongoDB connection, Redis caching       |
| `schemas.py`  | Data models             | Pydantic validation, MongoDB documents  |
| `routes/`     | API endpoints           | HTTP methods, request/response handling |

## 📚 API Documentation

### **🔓 Public Endpoints**

#### **Welcome & Health**

```http
GET /           # Welcome message with API info
GET /health     # System health check
```

#### **User Authentication**

```http
POST /users/register    # Register new user
POST /users/login       # Login and get JWT token
GET  /users/me          # Get current user info (requires auth)
POST /users/logout      # Logout and invalidate JWT token
```

### **🔒 Protected Endpoints (Require Authentication)**

#### **Blog Operations**

```http
GET    /blogs                    # Get all blogs (cached)
GET    /blogs/search?q=term      # Search blogs by title/content
GET    /blogs/{blog_id}          # Get specific blog
POST   /blogs                    # Create new blog (supports image upload)
PATCH  /blogs/{blog_id}          # Update existing blog
DELETE /blogs/{blog_id}          # Delete blog
```

## 🎯 Usage Examples

### **1. Register a User**

```bash
curl -X POST "http://localhost/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "securepassword"
  }'
```

### **2. Login to Get Token**

```bash
curl -X POST "http://localhost/users/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "securepassword"
  }'
```

**Response:**

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "token_type": "bearer"
}
```

### **3. Create a Blog Post**

```bash
curl -X POST "http://localhost/blogs" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -F "title=My First Blog" \
  -F "content=This is my awesome blog post!" \
  -F "image=@/path/to/your/image.jpg"
```

### **4. Get All Blogs**

```bash
curl -X GET "http://localhost/blogs" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### **5. Search Blogs**

```bash
curl -X GET "http://localhost/blogs/search?q=python" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### **6. Logout**

```bash
curl -X POST "http://localhost/users/logout" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Response:**

```json
{
  "message": "Logged out successfully",
  "user": "johndoe"
}
```

**Note:** After logout, the JWT token is immediately invalidated and cannot be used for further requests until you login again.

## 🔧 Troubleshooting

### **Common Issues**

#### **1. "python-multipart not installed"**

```bash
# Install the missing dependency
pip install python-multipart
```

#### **2. MongoDB Connection Failed**

```bash
# Make sure MongoDB is running
docker ps  # Check if mongodb container is running

# Or start MongoDB locally
mongod --dbpath /path/to/data
```

#### **3. Redis Connection Issues**

```bash
# Check if Redis is running
docker ps | grep redis

# Or start Redis
docker run -d -p 6379:6379 redis:7-alpine
```

#### **4. Port Already in Use**

```bash
# Find process using port 80
lsof -i :80

# Kill the process
kill -9 <PID>

# Or modify nginx.conf to use different port
```

#### **5. Authentication Errors**

- Make sure you're sending the JWT token in the Authorization header
- Format: `Authorization: Bearer <your_token>`
- Check if token is expired (default: 30 minutes)
- Check if token was logged out (blacklisted) - login again to get new token

### **Debugging Tips**

1. **Check API Documentation**: Visit `http://localhost/docs`
2. **Use MongoDB Compass**: Connect to `mongodb://localhost:27017` to inspect data
3. **Check Logs**: Look at Docker/container logs for error details
4. **Test Endpoints**: Use Postman or curl to test individual endpoints

## 📖 Learning Guide

### **Beginner Learning Path**

#### **Phase 1: Understanding the Basics**

1. **What is an API?**

   - APIs are like menus in restaurants
   - Frontend asks backend for data
   - Backend responds with JSON

2. **HTTP Methods**

   - `GET` - Read data
   - `POST` - Create data
   - `PATCH` - Update data
   - `DELETE` - Remove data

3. **Status Codes**
   - `200` - Success
   - `201` - Created
   - `400` - Bad Request
   - `401` - Unauthorized
   - `404` - Not Found
   - `500` - Server Error

#### **Phase 2: FastAPI Fundamentals**

1. **Route Decorators**

   ```python
   @app.get("/blogs")      # GET request
   @app.post("/blogs")     # POST request
   @app.patch("/blogs")    # UPDATE request
   @app.delete("/blogs")   # DELETE request
   ```

2. **Path Parameters**

   ```python
   @app.get("/blogs/{blog_id}")
   async def get_blog(blog_id: int):
       # blog_id is automatically converted to integer
   ```

3. **Query Parameters**
   ```python
   @app.get("/blogs/search")
   async def search_blogs(q: str):
       # q comes from ?q=search_term
   ```

#### **Phase 3: Database Concepts**

1. **MongoDB Documents**

   ```javascript
   // MongoDB document (like JSON)
   {
     "_id": ObjectId("..."),
     "title": "My Blog",
     "content": "Blog content",
     "blog_id": 1
   }
   ```

2. **Beanie ODM**
   ```python
   class Blog(Document):  # Document = MongoDB collection
       title: str        # Field with type validation
       content: str      # Required field
   ```

#### **Phase 4: Authentication**

1. **JWT Tokens**

    - Like a digital passport
    - Contains user information
    - Signed to prevent tampering
    - Can be blacklisted for logout

2. **Bearer Authentication**
    ```
    Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
    ```

3. **Token Blacklisting**
    ```python
    # Logout invalidates token immediately
    await redis.setex(f"blacklist:{token}", remaining_time, "revoked")

    # Check before processing requests
    is_blacklisted = await redis.get(f"blacklist:{token}")
    if is_blacklisted:
        raise HTTPException(status_code=401, detail="Token revoked")
    ```

### **Key Concepts to Remember**

#### **Async/Await**

```python
# Synchronous (blocking)
def get_data():
    result = database.query()
    return result

# Asynchronous (non-blocking)
async def get_data():
    result = await database.query()
    return result
```

#### **Dependency Injection**

```python
async def create_blog(
    blog_data: BlogCreate,
    current_user = Depends(get_current_user)  # Injected automatically
):
    # current_user is provided by FastAPI
```

#### **Caching Strategy**

```python
# Check cache first
cached_data = await redis.get("blogs:list")
if cached_data:
    return cached_data

# Get from database
data = await Blog.find().to_list()

# Save to cache
await redis.setex("blogs:list", 300, data)  # 5 minutes
```

### **Recommended Next Steps**

1. **Add Features**

   - User profiles with avatars
   - Blog categories/tags
   - Comments system
   - Like/favorite functionality

2. **Improve Security**

   - Password hashing with bcrypt
   - Rate limiting
   - Input sanitization
   - CORS configuration

3. **Add Testing**

   - Unit tests with pytest
   - Integration tests
   - API endpoint testing

4. **Deployment**
   - Deploy to cloud (Heroku, Railway, DigitalOcean)
   - Set up CI/CD pipeline
   - Add monitoring and logging

## 🧪 Testing

This project includes comprehensive testing with multiple test types:

### **Test Types Included**

#### **1. Unit Tests** (`tests/test_models.py`)

- Test data models and validation
- Test business logic functions
- Fast and isolated tests

#### **2. Integration Tests** (`tests/test_database.py`)

- Test database operations
- Test MongoDB and Redis interactions
- Test data persistence

#### **3. API Tests** (`tests/test_api.py`)

- Test all API endpoints
- Test authentication and authorization
- Test error handling

#### **4. API Integration Tests** (`tests/test_e2e.py`)

- Test complete API workflows (not browser-based)
- Test user registration → login → CRUD operations
- Test data consistency across operations
- Test concurrent requests and performance

### **Running Tests**

#### **Prerequisites**

```bash
# Install test dependencies
pip install -r requirements.txt
```

#### **Quick Test Run**

```bash
# Run all tests
python run_tests.py all

# Run specific test types
python run_tests.py unit        # Unit tests only
python run_tests.py integration # Integration tests only
python run_tests.py api         # API tests only
python run_tests.py e2e         # E2E tests only

# Run with coverage report
python run_tests.py coverage
```

#### **Manual Test Commands**

```bash
# Run all tests with pytest directly
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run specific test file
pytest tests/test_models.py

# Run tests with coverage
pytest tests/ --cov=. --cov-report=html
```

#### **Test Configuration**

- **Config file**: `pytest.ini`
- **Fixtures**: `tests/conftest.py`
- **Test discovery**: Automatic
- **Async support**: Built-in
- **Markers**: Custom test categories

### **Understanding Test Results**

#### **Test Output Example**

```
tests/test_models.py::TestBlogModel::test_blog_creation_valid PASSED
tests/test_models.py::TestBlogModel::test_blog_title_validation_empty PASSED
tests/test_api.py::TestBlogAPIEndpoints::test_create_blog_success PASSED
tests/test_e2e.py::TestBlogE2E::test_homepage_loads PASSED
```

#### **Coverage Report**

```
Name                 Stmts   Miss  Cover
----------------------------------------
main.py                25      0   100%
database.py            30      2    93%
schemas.py             45      1    98%
routes/blog_routes.py  60      3    95%
----------------------------------------
TOTAL                  160     6    96%
```

### **Writing Your Own Tests**

#### **Basic Test Structure**

```python
import pytest

def test_example():
    """Test basic functionality"""
    assert 1 + 1 == 2

@pytest.mark.asyncio
async def test_async_example():
    """Test async functionality"""
    result = await some_async_function()
    assert result is not None
```

#### **Using Fixtures**

```python
@pytest.mark.asyncio
async def test_with_fixture(client, auth_headers):
    """Test using shared fixtures"""
    response = await client.get("/blogs", headers=auth_headers)
    assert response.status_code == 200
```

#### **Test Categories**

```python
@pytest.mark.unit
def test_unit_example():
    """Fast, isolated unit test"""
    pass

@pytest.mark.integration
@pytest.mark.asyncio
async def test_integration_example():
    """Test with external dependencies"""
    pass
```

### **Continuous Integration**

#### **GitHub Actions Example**

```yaml
# .github/workflows/test.yml
name: Test
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest tests/ --cov=. --cov-report=xml
      - name: Upload coverage
        uses: codecov/codecov-action@v3
```

**It is a complete, production-ready blog API** with:

### **✅ Core Features**

- Modern Python technologies (FastAPI, MongoDB, Redis)
- Industry-standard security (JWT authentication)
- Performance optimizations (caching, indexing)
- Docker containerization
- File upload support
- Search functionality

### **✅ Professional Testing**

- Unit tests for code validation
- Integration tests for database operations
- API tests for endpoint validation
- E2E tests for user journey verification
- Coverage reporting and CI/CD ready

### **✅ Developer Experience**

- Comprehensive documentation
- Beginner-friendly comments
- Easy setup and deployment
- Troubleshooting guides
- Learning resources

## 🚀 **Next Steps**

### **Immediate Goals**

1. **Run the tests**: `python run_tests.py all`
2. **Explore the API**: Visit `http://localhost:8000/docs`
3. **Add features**: Comments, categories, user profiles
4. **Deploy**: Heroku, Railway, or DigitalOcean

### **Learning Goals**

1. **Master testing**: Write tests for new features
2. **Explore advanced topics**: WebSockets, background tasks
3. **Build more projects**: Apply these patterns
4. **Contribute**: Help improve open-source projects

---

**🎯 Remember**: Every expert was once a beginner. Keep building, keep learning, and most importantly - **keep coding!**

_This project is your foundation. Use it to launch your journey into modern web development!_ 🚀✨
