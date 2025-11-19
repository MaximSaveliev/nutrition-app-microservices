"""
AI Service - Microservice for AI-powered nutrition analysis and recipe generation
Uses Groq API for vision and text models
"""
from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional, Dict, List
from pydantic import BaseModel
import os
import json
import httpx
from groq import Groq


# Pydantic Models
class AnalyzeDishRequest(BaseModel):
    image_base64: str


class RecognizeIngredientsRequest(BaseModel):
    image_base64: str


class GenerateRecipeRequest(BaseModel):
    ingredients_text: str
    cuisine: Optional[str] = None
    dietary_restrictions: Optional[List[str]] = None
    spice_level: Optional[str] = None
    servings: int = 4
    cook_time_minutes: Optional[int] = None


class NutritionInfo(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    fiber_g: Optional[float] = 0
    sugar_g: Optional[float] = 0
    sodium_mg: Optional[float] = 0


class DishAnalysisResponse(BaseModel):
    dish_name: str
    portion_size: str
    nutrition: NutritionInfo
    confidence_score: float
    ingredients_detected: List[str]


# Configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8001")

# Groq client
groq_client = Groq(api_key=GROQ_API_KEY)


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
    print("🚀 AI Service starting...")
    yield
    print("🛑 AI Service shutting down...")


# FastAPI App
app = FastAPI(
    title="AI Service",
    description="AI-Powered Nutrition Analysis and Recipe Generation Microservice",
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
    return {"status": "healthy", "service": "ai-service"}


@app.post("/analyze-nutrition", response_model=DishAnalysisResponse)
async def analyze_nutrition(
    request: AnalyzeDishRequest,
    user: dict = Depends(verify_token)
):
    """Analyze nutrition from dish image using Groq Vision API"""
    prompt = """Analyze this food image and provide detailed nutrition information.

You MUST return a JSON object with these 5 required fields:
1. dish_name (string) - name of the dish
2. portion_size (string) - estimated weight/portion (e.g., "200g", "150g", "1 serving", "300g")
3. nutrition (object with ALL these numeric fields)
4. confidence_score (number 0-1)
5. ingredients_detected (array of strings)

EXACT JSON structure required:
{
  "dish_name": "Name of the dish",
  "portion_size": "200g",
  "nutrition": {
    "calories": 450,
    "protein_g": 35,
    "carbs_g": 45,
    "fat_g": 18,
    "fiber_g": 6,
    "sugar_g": 8,
    "sodium_mg": 650
  },
  "confidence_score": 0.85,
  "ingredients_detected": ["ingredient1", "ingredient2", "ingredient3"]
}

CRITICAL RULES:
- Estimate portion_size based on visual cues in the image (plate size, food volume, etc.)
- Use metric measurements (grams) when possible: "150g", "250g", "400g"
- The "nutrition" field MUST be a flat object (not nested)
- ALL 5 top-level fields are REQUIRED
- All nutrition values must be numbers, not strings
- Do NOT use nested objects like "Basic", "Vitamins", "Minerals"
- Return ONLY the JSON object, no markdown, no explanatory text"""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.2-90b-vision-preview",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": request.image_base64}
                    }
                ]
            }],
            temperature=0.3,
            max_tokens=1024
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if result_text.startswith("```"):
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]
        
        result = json.loads(result_text)
        
        return DishAnalysisResponse(**result)
    
    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to parse AI response: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Nutrition analysis failed: {str(e)}"
        )


@app.post("/recognize-ingredients")
async def recognize_ingredients(
    request: RecognizeIngredientsRequest,
    user: dict = Depends(verify_token)
):
    """Recognize ingredients from image using Groq Vision API"""
    prompt = """Analyze this image and list all ingredients you can identify.

Return a JSON object with this structure:
{
  "ingredients": ["ingredient1", "ingredient2", "ingredient3"],
  "confidence_score": 0.9
}

Be specific with ingredient names (e.g., "red bell pepper" not just "pepper").
Return ONLY the JSON object, no markdown, no explanatory text."""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.2-90b-vision-preview",
            messages=[{
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {
                        "type": "image_url",
                        "image_url": {"url": request.image_base64}
                    }
                ]
            }],
            temperature=0.3,
            max_tokens=512
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if result_text.startswith("```"):
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]
        
        result = json.loads(result_text)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingredient recognition failed: {str(e)}"
        )


@app.post("/generate-recipe")
async def generate_recipe(
    request: GenerateRecipeRequest,
    user: dict = Depends(verify_token)
):
    """Generate recipe from ingredients using Groq Text API"""
    dietary_info = ""
    if request.dietary_restrictions:
        dietary_info = f"\nDietary restrictions: {', '.join(request.dietary_restrictions)}"
    
    cuisine_info = f"\nCuisine style: {request.cuisine}" if request.cuisine else ""
    spice_info = f"\nSpice level: {request.spice_level}" if request.spice_level else ""
    time_info = f"\nMax cooking time: {request.cook_time_minutes} minutes" if request.cook_time_minutes else ""
    
    prompt = f"""Create a detailed recipe using these ingredients: {request.ingredients_text}
{cuisine_info}{dietary_info}{spice_info}{time_info}
Servings: {request.servings}

Return a JSON object with this EXACT structure:
{{
  "title": "Recipe Name",
  "description": "Brief description",
  "cuisine": "Cuisine type",
  "difficulty": "Easy/Medium/Hard",
  "prep_time_minutes": 15,
  "cook_time_minutes": 30,
  "servings": {request.servings},
  "ingredients": [
    {{"item": "ingredient name", "amount": "quantity", "unit": "measurement"}},
    {{"item": "ingredient name", "amount": "quantity", "unit": "measurement"}}
  ],
  "steps": [
    {{"step_number": 1, "instruction": "First step", "duration_minutes": 5}},
    {{"step_number": 2, "instruction": "Second step", "duration_minutes": 10}}
  ],
  "nutrition_per_serving": {{
    "calories": 350,
    "protein_g": 25,
    "carbs_g": 40,
    "fat_g": 12,
    "fiber_g": 6,
    "sugar_g": 5
  }},
  "tags": ["tag1", "tag2"]
}}

Return ONLY the JSON object, no markdown, no explanatory text."""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{
                "role": "user",
                "content": prompt
            }],
            temperature=0.7,
            max_tokens=2048
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Remove markdown code blocks if present
        if result_text.startswith("```"):
            result_text = result_text.split("```")[1]
            if result_text.startswith("json"):
                result_text = result_text[4:]
        
        result = json.loads(result_text)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Recipe generation failed: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
