"""
Notification Service - Microservice for handling notifications and events
Uses RabbitMQ for event-driven architecture
"""
from fastapi import FastAPI, Depends, HTTPException, status, Header
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
import os
import json
import httpx
import pika
import threading


# Pydantic Models
class NotificationEvent(BaseModel):
    user_id: str
    event_type: str
    title: str
    message: str
    data: Optional[dict] = None


# Configuration
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://auth-service:8001")

# In-memory notification storage (in production, use Redis or a database)
notifications_store = {}


# RabbitMQ Connection
def get_rabbitmq_connection():
    """Get RabbitMQ connection"""
    try:
        params = pika.URLParameters(RABBITMQ_URL)
        connection = pika.BlockingConnection(params)
        return connection
    except Exception as e:
        print(f"Failed to connect to RabbitMQ: {e}")
        return None


def publish_event(event_type: str, data: dict):
    """Publish event to RabbitMQ"""
    try:
        connection = get_rabbitmq_connection()
        if not connection:
            print("RabbitMQ not available, event not published")
            return
        
        channel = connection.channel()
        channel.queue_declare(queue='nutrition_events', durable=True)
        
        message = json.dumps({
            "event_type": event_type,
            "data": data,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        channel.basic_publish(
            exchange='',
            routing_key='nutrition_events',
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=2,  # make message persistent
            )
        )
        
        connection.close()
        print(f"Published event: {event_type}")
    
    except Exception as e:
        print(f"Failed to publish event: {e}")


def consume_events():
    """Consume events from RabbitMQ"""
    def callback(ch, method, properties, body):
        try:
            event = json.loads(body)
            print(f"Received event: {event['event_type']}")
            
            # Process event based on type
            event_type = event['event_type']
            data = event['data']
            
            if event_type == "meal_logged":
                # Check if user reached daily goal
                user_id = data.get('user_id')
                total_calories = data.get('total_calories', 0)
                calorie_goal = data.get('calorie_goal', 2000)
                
                if total_calories >= calorie_goal:
                    notification = NotificationEvent(
                        user_id=user_id,
                        event_type="goal_reached",
                        title="Daily Goal Reached! 🎉",
                        message=f"You've reached your daily calorie goal of {calorie_goal} calories!",
                        data={"calories": total_calories, "goal": calorie_goal}
                    )
                    
                    # Store notification
                    if user_id not in notifications_store:
                        notifications_store[user_id] = []
                    notifications_store[user_id].append(notification.model_dump())
            
            elif event_type == "recipe_created":
                user_id = data.get('author_id')
                recipe_title = data.get('title')
                
                notification = NotificationEvent(
                    user_id=user_id,
                    event_type="recipe_created",
                    title="Recipe Created! 🍳",
                    message=f"Your recipe '{recipe_title}' has been created successfully!",
                    data=data
                )
                
                if user_id not in notifications_store:
                    notifications_store[user_id] = []
                notifications_store[user_id].append(notification.model_dump())
            
            ch.basic_ack(delivery_tag=method.delivery_tag)
        
        except Exception as e:
            print(f"Error processing event: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag)
    
    try:
        connection = get_rabbitmq_connection()
        if not connection:
            print("RabbitMQ not available, consumer not started")
            return
        
        channel = connection.channel()
        channel.queue_declare(queue='nutrition_events', durable=True)
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue='nutrition_events', on_message_callback=callback)
        
        print("Started consuming events from RabbitMQ")
        channel.start_consuming()
    
    except Exception as e:
        print(f"Failed to start consumer: {e}")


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
    print("🚀 Notification Service starting...")
    
    # Start RabbitMQ consumer in background thread
    consumer_thread = threading.Thread(target=consume_events, daemon=True)
    consumer_thread.start()
    
    yield
    
    print("🛑 Notification Service shutting down...")


# FastAPI App
app = FastAPI(
    title="Notification Service",
    description="Event-Driven Notification Microservice",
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
    return {"status": "healthy", "service": "notification-service"}


@app.post("/publish-event")
async def publish_event_endpoint(event: NotificationEvent):
    """Publish an event to RabbitMQ (for testing or internal use)"""
    publish_event(event.event_type, event.model_dump())
    return {"message": "Event published", "success": True}


@app.get("/notifications")
async def get_notifications(
    unread_only: bool = True,
    user: dict = Depends(verify_token)
):
    """Get user notifications"""
    user_id = user["id"]
    
    if user_id not in notifications_store:
        return []
    
    notifications = notifications_store[user_id]
    
    if unread_only:
        notifications = [n for n in notifications if not n.get("read", False)]
    
    return notifications


@app.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    user: dict = Depends(verify_token)
):
    """Mark notification as read"""
    user_id = user["id"]
    
    if user_id not in notifications_store:
        raise HTTPException(status_code=404, detail="No notifications found")
    
    notifications = notifications_store[user_id]
    
    if notification_id >= len(notifications):
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notifications[notification_id]["read"] = True
    
    return {"message": "Notification marked as read", "success": True}


@app.delete("/notifications")
async def clear_notifications(user: dict = Depends(verify_token)):
    """Clear all notifications for user"""
    user_id = user["id"]
    
    if user_id in notifications_store:
        notifications_store[user_id] = []
    
    return {"message": "Notifications cleared", "success": True}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
