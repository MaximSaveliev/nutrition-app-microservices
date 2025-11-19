"""
API Gateway - Central entry point for all microservices
Routes requests to appropriate services
"""
from fastapi import FastAPI, Request, Response, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import httpx
import os
from typing import Optional
import base64


# Configuration
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8001")
NUTRITION_SERVICE_URL = os.getenv("NUTRITION_SERVICE_URL", "http://nutrition-service:8002")
AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai-service:8003")
RECIPE_SERVICE_URL = os.getenv("RECIPE_SERVICE_URL", "http://recipe-service:8004")
NOTIFICATION_SERVICE_URL = os.getenv("NOTIFICATION_SERVICE_URL", "http://notification-service:8005")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifecycle"""
    print("🚀 API Gateway starting...")
    yield
    print("🛑 API Gateway shutting down...")


# FastAPI App
app = FastAPI(
    title="Nutrition App API Gateway",
    description="Central API Gateway for Nutrition App Microservices",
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


# Helper function to forward requests
async def forward_request(
    url: str,
    method: str = "GET",
    headers: dict = None,
    json_data: dict = None,
    data: dict = None,
    files: dict = None,
    params: dict = None
):
    """Forward request to microservice"""
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            if method == "GET":
                response = await client.get(url, headers=headers, params=params)
            elif method == "POST":
                if files:
                    response = await client.post(url, headers=headers, data=data, files=files)
                else:
                    response = await client.post(url, headers=headers, json=json_data, params=params)
            elif method == "PUT":
                response = await client.put(url, headers=headers, json=json_data)
            elif method == "PATCH":
                response = await client.patch(url, headers=headers, json=json_data, params=params)
            elif method == "DELETE":
                response = await client.delete(url, headers=headers)
            else:
                raise HTTPException(status_code=405, detail="Method not allowed")
            
            return response
        
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Service unavailable: {str(e)}")


# Health Check
@app.get("/")
async def root():
    return {
        "message": "Nutrition App API Gateway",
        "version": "1.0.0",
        "services": {
            "auth": "/api/auth",
            "nutrition": "/api/nutrition",
            "ai": "/api/ai",
            "recipes": "/api/recipes",
            "notifications": "/api/notifications"
        }
    }


@app.get("/health")
async def health_check():
    """Check health of all services"""
    services = {}
    
    async with httpx.AsyncClient(timeout=5.0) as client:
        for service_name, url in [
            ("auth", f"{AUTH_SERVICE_URL}/health"),
            ("nutrition", f"{NUTRITION_SERVICE_URL}/health"),
            ("ai", f"{AI_SERVICE_URL}/health"),
            ("recipe", f"{RECIPE_SERVICE_URL}/health"),
            ("notification", f"{NOTIFICATION_SERVICE_URL}/health")
        ]:
            try:
                response = await client.get(url)
                services[service_name] = "healthy" if response.status_code == 200 else "unhealthy"
            except:
                services[service_name] = "unavailable"
    
    return {"status": "healthy", "services": services}


# ========== AUTH SERVICE ROUTES ==========

@app.post("/api/auth/signup")
async def signup(request: Request):
    body = await request.json()
    response = await forward_request(
        f"{AUTH_SERVICE_URL}/signup",
        method="POST",
        json_data=body
    )
    return response.json()


@app.post("/api/auth/login")
async def login(request: Request):
    body = await request.json()
    response = await forward_request(
        f"{AUTH_SERVICE_URL}/login",
        method="POST",
        json_data=body
    )
    return response.json()


@app.get("/api/auth/me")
async def get_me(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    response = await forward_request(
        f"{AUTH_SERVICE_URL}/me",
        method="GET",
        headers=headers,
        params={"token": token}
    )
    return response.json()


@app.post("/api/auth/logout")
async def logout(request: Request):
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    response = await forward_request(
        f"{AUTH_SERVICE_URL}/logout",
        method="POST",
        params={"token": token}
    )
    return response.json()


@app.patch("/api/auth/dietary-preferences")
async def update_dietary_preferences(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    response = await forward_request(
        f"{AUTH_SERVICE_URL}/dietary-preferences",
        method="PATCH",
        json_data=body,
        params={"token": token}
    )
    return response.json()


@app.patch("/api/auth/nutrition-goals")
async def update_nutrition_goals(request: Request):
    body = await request.json()
    token = request.headers.get("Authorization", "").replace("Bearer ", "")
    response = await forward_request(
        f"{AUTH_SERVICE_URL}/nutrition-goals",
        method="PATCH",
        json_data=body,
        params={"token": token}
    )
    return response.json()


# ========== NUTRITION SERVICE ROUTES ==========

@app.post("/api/nutrition/log-meal")
async def log_meal(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    response = await forward_request(
        f"{NUTRITION_SERVICE_URL}/log-meal",
        method="POST",
        headers=headers,
        json_data=body
    )
    return response.json()


@app.get("/api/nutrition/daily-log")
async def get_daily_log(request: Request, target_date: Optional[str] = None):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    params = {"target_date": target_date} if target_date else {}
    response = await forward_request(
        f"{NUTRITION_SERVICE_URL}/daily-log",
        method="GET",
        headers=headers,
        params=params
    )
    return response.json()


@app.get("/api/nutrition/daily-stats")
async def get_daily_stats(request: Request, target_date: Optional[str] = None):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    params = {"target_date": target_date} if target_date else {}
    response = await forward_request(
        f"{NUTRITION_SERVICE_URL}/daily-stats",
        method="GET",
        headers=headers,
        params=params
    )
    return response.json()


@app.get("/api/nutrition/weekly-stats")
async def get_weekly_stats(request: Request, days: int = 7):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    response = await forward_request(
        f"{NUTRITION_SERVICE_URL}/weekly-stats",
        method="GET",
        headers=headers,
        params={"days": days}
    )
    return response.json()


# ========== AI SERVICE ROUTES ==========

@app.post("/api/ai/analyze-nutrition")
async def analyze_nutrition(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    response = await forward_request(
        f"{AI_SERVICE_URL}/analyze-nutrition",
        method="POST",
        headers=headers,
        json_data=body
    )
    return response.json()


@app.post("/api/ai/recognize-ingredients")
async def recognize_ingredients(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    response = await forward_request(
        f"{AI_SERVICE_URL}/recognize-ingredients",
        method="POST",
        headers=headers,
        json_data=body
    )
    return response.json()


@app.post("/api/ai/generate-recipe")
async def generate_recipe(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    response = await forward_request(
        f"{AI_SERVICE_URL}/generate-recipe",
        method="POST",
        headers=headers,
        json_data=body
    )
    return response.json()


# Combined endpoint: analyze dish and log meal
@app.post("/api/nutrition/analyze-and-log")
async def analyze_and_log_dish(
    request: Request,
    file: UploadFile = File(...),
    meal_type: str = Form(...)
):
    """Analyze dish image and log the meal"""
    headers = {"Authorization": request.headers.get("Authorization", "")}
    
    # Read image and convert to base64
    image_content = await file.read()
    image_base64 = f"data:image/jpeg;base64,{base64.b64encode(image_content).decode('utf-8')}"
    
    # Analyze with AI service
    analyze_response = await forward_request(
        f"{AI_SERVICE_URL}/analyze-nutrition",
        method="POST",
        headers=headers,
        json_data={"image_base64": image_base64}
    )
    
    analysis_data = analyze_response.json()
    
    # Log meal to nutrition service
    log_data = {
        "dish_name": analysis_data["dish_name"],
        "nutrition": analysis_data["nutrition"],
        "meal_type": meal_type,
        "confidence_score": analysis_data.get("confidence_score")
    }
    
    log_response = await forward_request(
        f"{NUTRITION_SERVICE_URL}/log-meal",
        method="POST",
        headers=headers,
        json_data=log_data
    )
    
    return {
        "analysis": analysis_data,
        "logged_meal": log_response.json()
    }


# ========== RECIPE SERVICE ROUTES ==========

@app.post("/api/recipes")
async def create_recipe(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    response = await forward_request(
        f"{RECIPE_SERVICE_URL}/recipes",
        method="POST",
        headers=headers,
        json_data=body
    )
    return response.json()


@app.get("/api/recipes")
async def list_recipes(
    request: Request,
    cuisine: Optional[str] = None,
    difficulty: Optional[str] = None,
    max_cook_time: Optional[int] = None,
    search: Optional[str] = None
):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    params = {}
    if cuisine:
        params["cuisine"] = cuisine
    if difficulty:
        params["difficulty"] = difficulty
    if max_cook_time:
        params["max_cook_time"] = max_cook_time
    if search:
        params["search"] = search
    
    response = await forward_request(
        f"{RECIPE_SERVICE_URL}/recipes",
        method="GET",
        headers=headers,
        params=params
    )
    return response.json()


@app.get("/api/recipes/{recipe_id}")
async def get_recipe(request: Request, recipe_id: str):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    response = await forward_request(
        f"{RECIPE_SERVICE_URL}/recipes/{recipe_id}",
        method="GET",
        headers=headers
    )
    return response.json()


@app.put("/api/recipes/{recipe_id}")
async def update_recipe(request: Request, recipe_id: str):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    response = await forward_request(
        f"{RECIPE_SERVICE_URL}/recipes/{recipe_id}",
        method="PUT",
        headers=headers,
        json_data=body
    )
    return response.json()


@app.delete("/api/recipes/{recipe_id}")
async def delete_recipe(request: Request, recipe_id: str):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    response = await forward_request(
        f"{RECIPE_SERVICE_URL}/recipes/{recipe_id}",
        method="DELETE",
        headers=headers
    )
    return response.json()


# Combined endpoint: generate recipe with AI and save
@app.post("/api/recipes/generate-and-save")
async def generate_and_save_recipe(request: Request):
    """Generate recipe with AI and save it"""
    headers = {"Authorization": request.headers.get("Authorization", "")}
    body = await request.json()
    
    # Generate recipe with AI
    ai_response = await forward_request(
        f"{AI_SERVICE_URL}/generate-recipe",
        method="POST",
        headers=headers,
        json_data=body
    )
    
    recipe_data = ai_response.json()
    
    # Save recipe to recipe service
    save_response = await forward_request(
        f"{RECIPE_SERVICE_URL}/recipes",
        method="POST",
        headers=headers,
        json_data=recipe_data
    )
    
    return save_response.json()


# ========== NOTIFICATION SERVICE ROUTES ==========

@app.get("/api/notifications")
async def get_notifications(request: Request, unread_only: bool = True):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    response = await forward_request(
        f"{NOTIFICATION_SERVICE_URL}/notifications",
        method="GET",
        headers=headers,
        params={"unread_only": unread_only}
    )
    return response.json()


@app.post("/api/notifications/{notification_id}/read")
async def mark_notification_read(request: Request, notification_id: int):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    response = await forward_request(
        f"{NOTIFICATION_SERVICE_URL}/notifications/{notification_id}/read",
        method="POST",
        headers=headers
    )
    return response.json()


@app.delete("/api/notifications")
async def clear_notifications(request: Request):
    headers = {"Authorization": request.headers.get("Authorization", "")}
    response = await forward_request(
        f"{NOTIFICATION_SERVICE_URL}/notifications",
        method="DELETE",
        headers=headers
    )
    return response.json()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
