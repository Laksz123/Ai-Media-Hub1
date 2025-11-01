from fastapi import FastAPI, APIRouter, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone, timedelta
import jwt
from emergentintegrations.llm.chat import LlmChat, UserMessage
import asyncio
import random

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Settings
JWT_SECRET = os.environ.get('JWT_SECRET', 'secret-key')
JWT_ALGORITHM = "HS256"

# LLM API Key
LLM_API_KEY = os.environ.get('EMERGENT_LLM_KEY')

app = FastAPI()
api_router = APIRouter(prefix="/api")
security = HTTPBearer()

# Models
class User(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    telegram_id: int
    username: str
    first_name: Optional[str] = None
    balance: int = 100
    total_text: int = 0
    total_img: int = 0
    total_video: int = 0
    total_music: int = 0
    lang: str = "ru"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    telegram_id: int
    username: str
    first_name: Optional[str] = None

class UserLogin(BaseModel):
    telegram_id: int
    username: str
    first_name: Optional[str] = None

class Generation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    category: str  # text, image, video, music
    model_name: str
    prompt: str
    result: Optional[str] = None
    cost: int
    status: str = "pending"  # pending, completed, failed
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class GenerationCreate(BaseModel):
    category: str
    model_name: str
    prompt: str
    role: Optional[str] = "assistant"

class Transaction(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    amount: int
    type: str  # purchase, generation
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CoinPurchase(BaseModel):
    amount: int
    price: float

class AIModel(BaseModel):
    name: str
    category: str
    cost: int
    provider: str
    description: str

# Available models configuration
AVAILABLE_MODELS = {
    "text": [
        {"name": "gpt-4o-mini", "cost": 5, "provider": "openai", "description": "Универсальные тексты, посты"},
        {"name": "claude-3-5-haiku-20241022", "cost": 8, "provider": "anthropic", "description": "Рекламные и литературные тексты"},
        {"name": "gemini-1.5-pro", "cost": 10, "provider": "gemini", "description": "Аналитика, маркетинг"},
    ],
    "image": [
        {"name": "DALL-E 3", "cost": 15, "provider": "openai", "description": "Детализированные изображения"},
        {"name": "Midjourney V6", "cost": 12, "provider": "midjourney", "description": "Художественные арты"},
        {"name": "Ideogram V2", "cost": 10, "provider": "ideogram", "description": "Постеры и логотипы"},
    ],
    "video": [
        {"name": "Sora 2", "cost": 50, "provider": "openai", "description": "Фотореалистичные видео"},
        {"name": "Veo 3", "cost": 40, "provider": "google", "description": "Короткие клипы"},
        {"name": "Kling 2.5", "cost": 30, "provider": "kling", "description": "Анимация и ролики"},
    ],
    "music": [
        {"name": "Udio 2", "cost": 20, "provider": "udio", "description": "Полноценные треки"},
        {"name": "Suno V3", "cost": 15, "provider": "suno", "description": "Песни по запросу"},
        {"name": "Mubert Pro", "cost": 10, "provider": "mubert", "description": "Фоновые композиции"},
    ]
}

# JWT Helper Functions
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(days=30)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload.get("user_id")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Auth Routes
@api_router.post("/auth/login")
async def login(user_data: UserLogin):
    # Check if user exists
    user_doc = await db.users.find_one({"telegram_id": user_data.telegram_id}, {"_id": 0})
    
    if user_doc:
        # Convert ISO string timestamps back to datetime if needed
        if isinstance(user_doc.get('created_at'), str):
            user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
        user = User(**user_doc)
    else:
        # Create new user
        new_user = User(
            telegram_id=user_data.telegram_id,
            username=user_data.username,
            first_name=user_data.first_name,
            balance=100  # Welcome bonus
        )
        doc = new_user.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.users.insert_one(doc)
        user = new_user
    
    # Create JWT token
    token = create_access_token({"user_id": user.id, "telegram_id": user.telegram_id})
    
    return {
        "token": token,
        "user": user.model_dump()
    }

# User Routes
@api_router.get("/user/profile")
async def get_profile(user_id: str = Depends(verify_token)):
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    if isinstance(user_doc.get('created_at'), str):
        user_doc['created_at'] = datetime.fromisoformat(user_doc['created_at'])
    
    return user_doc

@api_router.put("/user/language")
async def update_language(lang: str, user_id: str = Depends(verify_token)):
    await db.users.update_one({"id": user_id}, {"$set": {"lang": lang}})
    return {"success": True, "lang": lang}

# Models Routes
@api_router.get("/models/{category}")
async def get_models(category: str):
    if category not in AVAILABLE_MODELS:
        raise HTTPException(status_code=404, detail="Category not found")
    return AVAILABLE_MODELS[category]

@api_router.get("/models")
async def get_all_models():
    return AVAILABLE_MODELS

# Generation Routes
@api_router.post("/generate")
async def generate_content(gen_data: GenerationCreate, user_id: str = Depends(verify_token)):
    # Get user
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Find model and cost
    model_info = None
    for model in AVAILABLE_MODELS.get(gen_data.category, []):
        if model["name"] == gen_data.model_name:
            model_info = model
            break
    
    if not model_info:
        raise HTTPException(status_code=404, detail="Model not found")
    
    cost = model_info["cost"]
    
    # Check balance
    if user_doc["balance"] < cost:
        raise HTTPException(status_code=402, detail="Insufficient balance")
    
    # Create generation record
    generation = Generation(
        user_id=user_id,
        category=gen_data.category,
        model_name=gen_data.model_name,
        prompt=gen_data.prompt,
        cost=cost,
        status="processing"
    )
    
    gen_doc = generation.model_dump()
    gen_doc['created_at'] = gen_doc['created_at'].isoformat()
    await db.generations.insert_one(gen_doc)
    
    # Deduct balance
    new_balance = user_doc["balance"] - cost
    await db.users.update_one(
        {"id": user_id},
        {"$set": {"balance": new_balance}, "$inc": {f"total_{gen_data.category}": 1}}
    )
    
    # Record transaction
    transaction = Transaction(
        user_id=user_id,
        amount=-cost,
        type="generation"
    )
    trans_doc = transaction.model_dump()
    trans_doc['created_at'] = trans_doc['created_at'].isoformat()
    await db.transactions.insert_one(trans_doc)
    
    # Process generation based on category
    result = None
    status = "completed"
    
    try:
        if gen_data.category == "text":
            # Real LLM integration for text
            result = await generate_text(gen_data.prompt, gen_data.model_name, model_info["provider"], gen_data.role)
        elif gen_data.category == "image":
            # Mock for images
            result = f"https://picsum.photos/seed/{generation.id}/800/600"
        elif gen_data.category == "video":
            # Mock for videos
            result = f"https://sample-videos.com/video321/mp4/720/big_buck_bunny_720p_1mb.mp4"
        elif gen_data.category == "music":
            # Mock for music
            result = f"https://www.soundhelix.com/examples/mp3/SoundHelix-Song-{random.randint(1,16)}.mp3"
    except Exception as e:
        status = "failed"
        result = str(e)
    
    # Update generation with result
    await db.generations.update_one(
        {"id": generation.id},
        {"$set": {"result": result, "status": status}}
    )
    
    return {
        "id": generation.id,
        "status": status,
        "result": result,
        "cost": cost,
        "new_balance": new_balance
    }

async def generate_text(prompt: str, model_name: str, provider: str, role: str = "assistant"):
    """Generate text using LLM"""
    system_messages = {
        "copywriter": "Ты — профессиональный копирайтер. Создавай яркие тексты для соцсетей, рекламы и блогов.",
        "marketer": "Ты — опытный маркетолог. Создавай эффективные посты, лендинги и офферы.",
        "screenwriter": "Ты — талантливый сценарист. Пиши сценарии для видео и подкастов.",
        "journalist": "Ты — журналист. Создавай новости, статьи и аналитику.",
        "writer": "Ты — писатель. Пиши истории, рассказы и диалоги.",
        "assistant": "Ты — полезный AI-ассистент. Помогай с универсальными задачами."
    }
    
    system_message = system_messages.get(role, system_messages["assistant"])
    
    chat = LlmChat(
        api_key=LLM_API_KEY,
        session_id=str(uuid.uuid4()),
        system_message=system_message
    ).with_model(provider, model_name)
    
    user_message = UserMessage(text=prompt)
    response = await chat.send_message(user_message)
    
    return response

# Generations History
@api_router.get("/generations")
async def get_generations(user_id: str = Depends(verify_token), limit: int = 20):
    generations = await db.generations.find(
        {"user_id": user_id},
        {"_id": 0}
    ).sort("created_at", -1).limit(limit).to_list(limit)
    
    for gen in generations:
        if isinstance(gen.get('created_at'), str):
            gen['created_at'] = datetime.fromisoformat(gen['created_at'])
    
    return generations

# Coins/Balance Routes
@api_router.post("/coins/purchase")
async def purchase_coins(purchase: CoinPurchase, user_id: str = Depends(verify_token)):
    # Mock payment - in real app, integrate with payment provider
    user_doc = await db.users.find_one({"id": user_id}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_balance = user_doc["balance"] + purchase.amount
    await db.users.update_one({"id": user_id}, {"$set": {"balance": new_balance}})
    
    # Record transaction
    transaction = Transaction(
        user_id=user_id,
        amount=purchase.amount,
        type="purchase"
    )
    trans_doc = transaction.model_dump()
    trans_doc['created_at'] = trans_doc['created_at'].isoformat()
    await db.transactions.insert_one(trans_doc)
    
    return {
        "success": True,
        "new_balance": new_balance,
        "amount": purchase.amount
    }

@api_router.get("/transactions")
async def get_transactions(user_id: str = Depends(verify_token), limit: int = 20):
    transactions = await db.transactions.find(
        {"user_id": user_id},
        {"_id": 0}
    ).sort("created_at", -1).limit(limit).to_list(limit)
    
    for trans in transactions:
        if isinstance(trans.get('created_at'), str):
            trans['created_at'] = datetime.fromisoformat(trans['created_at'])
    
    return transactions

# Include router
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()