"""
Nutrition Service - Microservice for nutrition tracking and meal logging
Handles dish analysis results, daily logs, and nutrition statistics
"""
from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional
from datetime import date, datetime, timedelta
from pydantic import BaseModel
import os
import httpx
from supabase import create_client, Client


# Pydantic Models
class NutritionInfo(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: Optional[float] = 0
    sugar_g: Optional[float] = 0
    sodium_mg: Optional[float] = 0


class LogScannedDishRequest(BaseModel):
    dish_name: str
    nutrition: NutritionInfo
    meal_type: str
    image_url: Optional[str] = None
    confidence_score: Optional[float] = None


class ScannedDishEntry(BaseModel):
    id: str
    user_id: str
    dish_name: str
    nutrition: NutritionInfo
    meal_type: Optional[str]
    image_url: Optional[str]
    confidence_score: Optional[float]
    scanned_at: datetime


class DailyNutritionSummary(BaseModel):
    date: date
    total_calories: float
    total_protein: float
    total_carbs: float
    total_fat: float
    total_fiber: float
    total_sugar: float
    meals: list[ScannedDishEntry]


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


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle"""
    print("🚀 Nutrition Service starting...")
    yield
    print("🛑 Nutrition Service shutting down...")


# FastAPI App
app = FastAPI(
    title="Nutrition Service",
    description="Nutrition Tracking and Meal Logging Microservice",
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
    return {"status": "healthy", "service": "nutrition-service"}


@app.post("/log-meal", response_model=ScannedDishEntry)
async def log_meal(
    request: LogScannedDishRequest,
    user: dict = Depends(verify_token)
):
    """Log a meal to the user's daily nutrition tracker"""
    try:
        result = supabase.table("scanned_dishes").insert({
            "user_id": user["id"],
            "dish_name": request.dish_name,
            "nutrition": request.nutrition.model_dump(),
            "meal_type": request.meal_type,
            "image_url": request.image_url,
            "confidence_score": request.confidence_score
        }).execute()
        
        return ScannedDishEntry(**result.data[0])
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log meal: {str(e)}"
        )


@app.get("/daily-log", response_model=DailyNutritionSummary)
async def get_daily_log(
    target_date: Optional[date] = None,
    user: dict = Depends(verify_token)
):
    """Get daily nutrition log for a specific date"""
    if not target_date:
        target_date = date.today()
    
    try:
        # Query scanned dishes for the date
        start_datetime = datetime.combine(target_date, datetime.min.time())
        end_datetime = datetime.combine(target_date, datetime.max.time())
        
        result = supabase.table("scanned_dishes").select("*").eq(
            "user_id", user["id"]
        ).gte("scanned_at", start_datetime.isoformat()).lte(
            "scanned_at", end_datetime.isoformat()
        ).order("scanned_at", desc=False).execute()
        
        meals = [ScannedDishEntry(**item) for item in result.data]
        
        # Calculate totals
        total_calories = sum(meal.nutrition.calories for meal in meals)
        total_protein = sum(meal.nutrition.protein_g for meal in meals)
        total_carbs = sum(meal.nutrition.carbs_g for meal in meals)
        total_fat = sum(meal.nutrition.fat_g for meal in meals)
        total_fiber = sum(meal.nutrition.fiber_g or 0 for meal in meals)
        total_sugar = sum(meal.nutrition.sugar_g or 0 for meal in meals)
        
        return DailyNutritionSummary(
            date=target_date,
            total_calories=total_calories,
            total_protein=total_protein,
            total_carbs=total_carbs,
            total_fat=total_fat,
            total_fiber=total_fiber,
            total_sugar=total_sugar,
            meals=meals
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch daily log: {str(e)}"
        )


@app.get("/daily-stats")
async def get_daily_stats(
    target_date: Optional[date] = None,
    user: dict = Depends(verify_token)
):
    """Get daily nutrition statistics"""
    daily_log = await get_daily_log(target_date, user)
    
    # Get user goals from auth service
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{AUTH_SERVICE_URL}/me",
                params={"token": user.get("access_token", "")},
                timeout=5.0
            )
            user_profile = response.json() if response.status_code == 200 else {}
    except:
        user_profile = {}
    
    calorie_goal = user_profile.get("daily_calorie_goal", 2000)
    protein_goal = user_profile.get("daily_protein_goal", 150)
    
    return {
        "date": daily_log.date,
        "total_calories": daily_log.total_calories,
        "total_protein": daily_log.total_protein,
        "total_carbs": daily_log.total_carbs,
        "total_fat": daily_log.total_fat,
        "calorie_goal": calorie_goal,
        "protein_goal": protein_goal,
        "calories_remaining": max(0, calorie_goal - daily_log.total_calories),
        "protein_remaining": max(0, protein_goal - daily_log.total_protein),
        "meals_logged": len(daily_log.meals)
    }


@app.get("/weekly-stats")
async def get_weekly_stats(
    days: int = 7,
    user: dict = Depends(verify_token)
):
    """Get weekly nutrition statistics"""
    end_date = date.today()
    start_date = end_date - timedelta(days=days-1)
    
    weekly_data = []
    
    for i in range(days):
        current_date = start_date + timedelta(days=i)
        daily_log = await get_daily_log(current_date, user)
        
        weekly_data.append({
            "date": current_date.isoformat(),
            "calories": daily_log.total_calories,
            "protein": daily_log.total_protein,
            "carbs": daily_log.total_carbs,
            "fat": daily_log.total_fat
        })
    
    return {
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "days": weekly_data
    }


@app.delete("/meals/{meal_id}")
async def delete_meal(
    meal_id: str,
    user: dict = Depends(verify_token)
):
    """Delete a logged meal"""
    try:
        result = supabase.table("scanned_dishes").delete().eq(
            "id", meal_id
        ).eq("user_id", user["id"]).execute()
        
        if not result.data:
            raise HTTPException(status_code=404, detail="Meal not found")
        
        return {"message": "Meal deleted successfully", "success": True}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete meal: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
