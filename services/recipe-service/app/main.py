"""
Recipe Service - Microservice for recipe management
Handles recipe CRUD operations, search, and filtering
"""
from fastapi import FastAPI, Depends, HTTPException, status, Header, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from enum import Enum
import os
import httpx
from supabase import create_client, Client
import base64


# Enums
class CuisineType(str, Enum):
    ITALIAN = "Italian"
    MEXICAN = "Mexican"
    CHINESE = "Chinese"
    JAPANESE = "Japanese"
    INDIAN = "Indian"
    THAI = "Thai"
    MEDITERRANEAN = "Mediterranean"
    AMERICAN = "American"
    FRENCH = "French"
    KOREAN = "Korean"
    VIETNAMESE = "Vietnamese"
    MIDDLE_EASTERN = "Middle Eastern"
    GREEK = "Greek"
    SPANISH = "Spanish"
    OTHER = "Other"


class DietaryRestriction(str, Enum):
    VEGAN = "Vegan"
    VEGETARIAN = "Vegetarian"
    GLUTEN_FREE = "Gluten-free"
    DAIRY_FREE = "Dairy-free"
    NUT_FREE = "Nut-free"
    KETO = "Keto"
    PALEO = "Paleo"
    LOW_CARB = "Low-carb"
    HALAL = "Halal"
    KOSHER = "Kosher"


class DifficultyLevel(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


# Pydantic Models
class IngredientItem(BaseModel):
    item: str
    amount: str
    unit: Optional[str] = None


class RecipeStep(BaseModel):
    step_number: int
    instruction: str
    duration_minutes: Optional[int] = None


class NutritionInfo(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: Optional[float] = 0
    sugar_g: Optional[float] = 0


class RecipeCreateRequest(BaseModel):
    title: str
    description: str
    cuisine: CuisineType
    difficulty: DifficultyLevel
    prep_time_minutes: int
    cook_time_minutes: int
    servings: int
    ingredients: List[IngredientItem]
    steps: List[RecipeStep]
    nutrition_per_serving: NutritionInfo
    tags: Optional[List[str]] = []
    dietary_restrictions: Optional[List[DietaryRestriction]] = []
    image_url: Optional[str] = None
    is_public: bool = True


class RecipeResponse(BaseModel):
    id: str
    title: str
    description: str
    cuisine: str
    difficulty: str
    prep_time_minutes: int
    cook_time_minutes: int
    servings: int
    ingredients: List[IngredientItem]
    steps: List[RecipeStep]
    nutrition_per_serving: NutritionInfo
    tags: List[str]
    dietary_restrictions: List[str]
    image_url: Optional[str]
    is_public: bool
    author_id: str
    created_at: datetime
    updated_at: datetime


# Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8001")

# Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)


# Dependencies
async def verify_token(authorization: str = Header(None)) -> dict:
    """Verify token with auth service"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    
    token = authorization.replace("Bearer ", "")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                f"{AUTH_SERVICE_URL}/verify",
                params={"token": token},
                timeout=5.0
            )
            if response.status_code == 200:
                return response.json()["user"]
            else:
                raise HTTPException(status_code=401, detail="Invalid token")
        except httpx.RequestError:
            raise HTTPException(status_code=503, detail="Auth service unavailable")


async def optional_auth(authorization: str = Header(None)) -> Optional[dict]:
    """Optional authentication"""
    if not authorization:
        return None
    try:
        return await verify_token(authorization)
    except:
        return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle"""
    print("🚀 Recipe Service starting...")
    yield
    print("🛑 Recipe Service shutting down...")


# FastAPI App
app = FastAPI(
    title="Recipe Service",
    description="Recipe Management Microservice",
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
    return {"status": "healthy", "service": "recipe-service"}


@app.post("/recipes", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
async def create_recipe(
    recipe: RecipeCreateRequest,
    user: dict = Depends(verify_token)
):
    """Create a new recipe"""
    try:
        recipe_data = {
            "title": recipe.title,
            "description": recipe.description,
            "cuisine": recipe.cuisine,
            "difficulty": recipe.difficulty,
            "prep_time_minutes": recipe.prep_time_minutes,
            "cook_time_minutes": recipe.cook_time_minutes,
            "servings": recipe.servings,
            "ingredients": [ing.model_dump() for ing in recipe.ingredients],
            "steps": [step.model_dump() for step in recipe.steps],
            "nutrition_per_serving": recipe.nutrition_per_serving.model_dump(),
            "tags": recipe.tags or [],
            "dietary_restrictions": recipe.dietary_restrictions or [],
            "image_url": recipe.image_url,
            "is_public": recipe.is_public,
            "author_id": user["id"]
        }
        
        result = supabase.table("recipes").insert(recipe_data).execute()
        
        return RecipeResponse(**result.data[0])
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create recipe: {str(e)}"
        )


@app.get("/recipes", response_model=List[RecipeResponse])
async def list_recipes(
    cuisine: Optional[str] = None,
    difficulty: Optional[str] = None,
    max_cook_time: Optional[int] = None,
    dietary_restrictions: Optional[str] = None,
    search: Optional[str] = None,
    is_public: Optional[bool] = None,
    user: Optional[dict] = Depends(optional_auth)
):
    """List recipes with filters"""
    try:
        query = supabase.table("recipes").select("*")
        
        # Apply filters
        if cuisine:
            query = query.eq("cuisine", cuisine)
        
        if difficulty:
            query = query.eq("difficulty", difficulty)
        
        if max_cook_time:
            query = query.lte("cook_time_minutes", max_cook_time)
        
        if dietary_restrictions:
            restrictions_list = dietary_restrictions.split(",")
            query = query.contains("dietary_restrictions", restrictions_list)
        
        if search:
            query = query.ilike("title", f"%{search}%")
        
        # Show public recipes or user's own recipes
        if user:
            query = query.or_(f"is_public.eq.true,author_id.eq.{user['id']}")
        else:
            query = query.eq("is_public", True)
        
        query = query.order("created_at", desc=True)
        
        result = query.execute()
        
        return [RecipeResponse(**item) for item in result.data]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch recipes: {str(e)}"
        )


@app.get("/recipes/{recipe_id}", response_model=RecipeResponse)
async def get_recipe(
    recipe_id: str,
    user: Optional[dict] = Depends(optional_auth)
):
    """Get a single recipe by ID"""
    try:
        result = supabase.table("recipes").select("*").eq("id", recipe_id).single().execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Recipe not found")
        
        recipe = result.data
        
        # Check if user can access this recipe
        if not recipe["is_public"] and (not user or user["id"] != recipe["author_id"]):
            raise HTTPException(status_code=403, detail="Access denied")
        
        return RecipeResponse(**recipe)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch recipe: {str(e)}"
        )


@app.put("/recipes/{recipe_id}", response_model=RecipeResponse)
async def update_recipe(
    recipe_id: str,
    recipe: RecipeCreateRequest,
    user: dict = Depends(verify_token)
):
    """Update a recipe"""
    try:
        # Check if recipe exists and belongs to user
        existing = supabase.table("recipes").select("*").eq("id", recipe_id).single().execute()
        
        if not existing.data:
            raise HTTPException(status_code=404, detail="Recipe not found")
        
        if existing.data["author_id"] != user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized to update this recipe")
        
        update_data = {
            "title": recipe.title,
            "description": recipe.description,
            "cuisine": recipe.cuisine,
            "difficulty": recipe.difficulty,
            "prep_time_minutes": recipe.prep_time_minutes,
            "cook_time_minutes": recipe.cook_time_minutes,
            "servings": recipe.servings,
            "ingredients": [ing.model_dump() for ing in recipe.ingredients],
            "steps": [step.model_dump() for step in recipe.steps],
            "nutrition_per_serving": recipe.nutrition_per_serving.model_dump(),
            "tags": recipe.tags or [],
            "dietary_restrictions": recipe.dietary_restrictions or [],
            "image_url": recipe.image_url,
            "is_public": recipe.is_public
        }
        
        result = supabase.table("recipes").update(update_data).eq("id", recipe_id).execute()
        
        return RecipeResponse(**result.data[0])
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update recipe: {str(e)}"
        )


@app.delete("/recipes/{recipe_id}")
async def delete_recipe(
    recipe_id: str,
    user: dict = Depends(verify_token)
):
    """Delete a recipe"""
    try:
        # Check if recipe exists and belongs to user
        existing = supabase.table("recipes").select("*").eq("id", recipe_id).single().execute()
        
        if not existing.data:
            raise HTTPException(status_code=404, detail="Recipe not found")
        
        if existing.data["author_id"] != user["id"]:
            raise HTTPException(status_code=403, detail="Not authorized to delete this recipe")
        
        supabase.table("recipes").delete().eq("id", recipe_id).execute()
        
        return {"message": "Recipe deleted successfully", "success": True}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete recipe: {str(e)}"
        )


@app.post("/upload-image")
async def upload_recipe_image(
    file: UploadFile = File(...),
    user: dict = Depends(verify_token)
):
    """Upload recipe image to Supabase Storage"""
    try:
        if not file.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read file content
        content = await file.read()
        
        # Upload to Supabase Storage
        filename = f"recipes/{user['id']}/{file.filename}"
        supabase.storage.from_("recipe-images").upload(filename, content)
        
        # Get public URL
        url = supabase.storage.from_("recipe-images").get_public_url(filename)
        
        return {"url": url}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
