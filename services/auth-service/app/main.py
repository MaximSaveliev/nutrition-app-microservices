"""
Auth Service - Microservice for authentication and user management
Handles JWT tokens, user registration, login, and profile management
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional
from datetime import datetime
import os
from supabase import create_client, Client
from pydantic import BaseModel, EmailStr


# Pydantic Models
class UserSignUpRequest(BaseModel):
    email: EmailStr
    password: str
    repeat_password: str
    nickname: str


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: str
    user: dict


class AuthResponse(BaseModel):
    message: str
    success: bool


class UserResponse(BaseModel):
    id: str
    email: str
    nickname: Optional[str] = None
    dietary_restrictions: Optional[list] = []
    preferred_cuisines: Optional[list] = []
    daily_calorie_goal: Optional[int] = 2000
    daily_protein_goal: Optional[int] = 150


class UpdateDietaryPreferencesRequest(BaseModel):
    dietary_restrictions: list[str]


class UpdatePreferredCuisinesRequest(BaseModel):
    preferred_cuisines: list[str]


class UpdateNutritionGoalsRequest(BaseModel):
    daily_calorie_goal: Optional[int] = None
    daily_protein_goal: Optional[int] = None


# Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")

# Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)


# Dependencies
def get_supabase() -> Client:
    return supabase


async def verify_token(token: str) -> dict:
    """Verify JWT token and return user data"""
    try:
        user = supabase.auth.get_user(token)
        return user.user.model_dump()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle"""
    print("🚀 Auth Service starting...")
    yield
    print("🛑 Auth Service shutting down...")


# FastAPI App
app = FastAPI(
    title="Auth Service",
    description="Authentication and User Management Microservice",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Routes
@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "auth-service"}


@app.post("/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def signup(user_data: UserSignUpRequest, db: Client = Depends(get_supabase)):
    """Register new user"""
    if user_data.password != user_data.repeat_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    if len(user_data.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters"
        )
    
    try:
        # Create user in Supabase Auth
        auth_response = db.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password,
            "options": {
                "data": {
                    "nickname": user_data.nickname
                }
            }
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User registration failed"
            )
        
        # Create user profile
        db.table("users").insert({
            "id": auth_response.user.id,
            "email": user_data.email,
            "nickname": user_data.nickname,
            "dietary_restrictions": [],
            "preferred_cuisines": [],
            "daily_calorie_goal": 2000,
            "daily_protein_goal": 150
        }).execute()
        
        return TokenResponse(
            access_token=auth_response.session.access_token,
            token_type="bearer",
            expires_in=auth_response.session.expires_in,
            refresh_token=auth_response.session.refresh_token,
            user=auth_response.user.model_dump()
        )
    
    except Exception as e:
        if "already registered" in str(e).lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Registration failed: {str(e)}"
        )


@app.post("/login", response_model=TokenResponse)
async def login(credentials: UserLoginRequest, db: Client = Depends(get_supabase)):
    """Login user"""
    try:
        auth_response = db.auth.sign_in_with_password({
            "email": credentials.email,
            "password": credentials.password
        })
        
        if not auth_response.user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        return TokenResponse(
            access_token=auth_response.session.access_token,
            token_type="bearer",
            expires_in=auth_response.session.expires_in,
            refresh_token=auth_response.session.refresh_token,
            user=auth_response.user.model_dump()
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )


@app.post("/verify")
async def verify_token_endpoint(token: str):
    """Verify JWT token (used by other services)"""
    user_data = await verify_token(token)
    return {"valid": True, "user": user_data}


@app.get("/me", response_model=UserResponse)
async def get_current_user(token: str, db: Client = Depends(get_supabase)):
    """Get current user profile"""
    user_data = await verify_token(token)
    
    # Get user profile from database
    profile = db.table("users").select("*").eq("id", user_data["id"]).single().execute()
    
    if profile.data:
        return UserResponse(**profile.data)
    
    return UserResponse(
        id=user_data["id"],
        email=user_data["email"]
    )


@app.patch("/dietary-preferences", response_model=UserResponse)
async def update_dietary_preferences(
    token: str,
    preferences: UpdateDietaryPreferencesRequest,
    db: Client = Depends(get_supabase)
):
    """Update user's dietary restrictions"""
    user_data = await verify_token(token)
    
    result = db.table("users").update({
        "dietary_restrictions": preferences.dietary_restrictions
    }).eq("id", user_data["id"]).execute()
    
    return UserResponse(**result.data[0])


@app.patch("/preferred-cuisines", response_model=UserResponse)
async def update_preferred_cuisines(
    token: str,
    preferences: UpdatePreferredCuisinesRequest,
    db: Client = Depends(get_supabase)
):
    """Update user's preferred cuisines"""
    user_data = await verify_token(token)
    
    result = db.table("users").update({
        "preferred_cuisines": preferences.preferred_cuisines
    }).eq("id", user_data["id"]).execute()
    
    return UserResponse(**result.data[0])


@app.patch("/nutrition-goals", response_model=UserResponse)
async def update_nutrition_goals(
    token: str,
    goals: UpdateNutritionGoalsRequest,
    db: Client = Depends(get_supabase)
):
    """Update user's daily nutrition goals"""
    user_data = await verify_token(token)
    
    update_data = {}
    if goals.daily_calorie_goal is not None:
        update_data["daily_calorie_goal"] = goals.daily_calorie_goal
    if goals.daily_protein_goal is not None:
        update_data["daily_protein_goal"] = goals.daily_protein_goal
    
    result = db.table("users").update(update_data).eq("id", user_data["id"]).execute()
    
    return UserResponse(**result.data[0])


@app.post("/logout", response_model=AuthResponse)
async def logout(token: str, db: Client = Depends(get_supabase)):
    """Logout user"""
    try:
        db.auth.sign_out()
        return AuthResponse(message="Logout successful", success=True)
    except Exception as e:
        return AuthResponse(message="Logout completed", success=True)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
