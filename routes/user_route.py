# routes/user_route.py - User authentication and management
# Handles user registration, login, and JWT token validation

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from schemas import User, LoginRequest
from database import db, redis_client
import jwt
import datetime
import os

# JWT Configuration
# SECRET_KEY should be set in environment variables for security
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

# HTTP Bearer token authentication scheme
security = HTTPBearer()

# Create router for user-related endpoints
router = APIRouter(
    prefix="/users",
    tags=["users"]
)

@router.post("/login")
async def login(request: LoginRequest):
    user = await User.find_one({"username": request.username, "password": request.password})
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = jwt.encode({"username": user.username, "role": user.role, "exp": datetime.datetime.now() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)}, SECRET_KEY, algorithm=ALGORITHM)
    return {"access_token": token, "token_type": "bearer"}

@router.post("/register")
async def register(request: LoginRequest):
    existing = await User.find_one({"username": request.username})
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")
    # Check if any user exists, if not, make admin
    first_user = await User.find_one()
    role = "admin" if first_user is None else "user"
    user = User(username=request.username, password=request.password, role=role)  # In real app, hash password
    await user.insert()
    return {"message": f"User registered as {role}"}

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        # Check if token is blacklisted
        token = credentials.credentials
        is_blacklisted = await redis_client.get(f"blacklist:{token}")
        if is_blacklisted:
            raise HTTPException(status_code=401, detail="Token has been revoked")

        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("username")
        role = payload.get("role", "user")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid token")
        return {"username": username, "role": role}
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

@router.get("/me")
async def get_me(user: dict = Depends(get_current_user)):
    return user

@router.post("/logout")
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security), user: dict = Depends(get_current_user)):
    """
    Logout endpoint - Blacklists the token to invalidate it immediately
    """
    token = credentials.credentials
    try:
        # Decode token to get expiration time
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"verify_exp": False})
        exp = payload.get("exp")
        if exp:
            # Calculate remaining time until expiration
            remaining_time = exp - int(datetime.datetime.now().timestamp())
            if remaining_time > 0:
                # Blacklist the token with remaining expiration time
                await redis_client.setex(f"blacklist:{token}", remaining_time, "revoked")
    except:
        pass  # If token decode fails, still proceed with logout

    return {"message": "Logged out successfully", "user": user["username"]}