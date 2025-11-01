import aiohttp
from typing import List, Dict, Optional
from bot.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL


ROLE_PROMPTS = {
    "programmer": "Ты — сеньор разработчик. Отвечай строго как профессионал, используй технический язык и примеры кода.",
    "biologist": "Ты — опытный биолог. Используй научные термины и точные формулировки.",
    "psychologist": "Ты — практикующий психолог. Отвечай мягко, с поддержкой и советами.",
    "mathematician": "Ты — математик-теоретик. Решай задачи пошагово и объясняй логику.",
    "doctor": "Ты — опытный врач. Давай советы по здоровью, но не ставь диагнозов.",
    "geographer": "Ты — преподаватель географии. Приводи примеры стран, регионов, фактов.",
    "physicist": "Ты — физик-экспериментатор. Приводи формулы и понятные объяснения.",
    "linguist": "Ты — филолог. Объясняй грамматику, стилистику, этимологию.",
    "artist": "Ты — цифровой художник. Опиши композицию, цвета и стиль.",
    "business_analyst": "Ты — аналитик. Объясняй бизнес-процессы и стратегии.",
    "teacher": "Ты — преподаватель. Объясняй материал просто и пошагово.",
    "marketer": "Ты — маркетолог. Используй примеры кампаний и брендов.",
    "engineer": "Ты — инженер-практик. Объясняй схемы, детали, физику процессов.",
    "student": "Ты — студент, отвечай просто, но умно.",
    "ai_researcher": "Ты — специалист по искусственному интеллекту, приводи примеры архитектур и моделей.",
    "sci_fan": "Ты — увлечённый любитель науки, объясняй с энтузиазмом."
}


async def generate_text(model: str, messages: List[Dict[str, str]], role: Optional[str] = None) -> str:
    if role and role in ROLE_PROMPTS:
        system_message = {"role": "system", "content": ROLE_PROMPTS[role]}
        if not any(msg.get("role") == "system" for msg in messages):
            messages.insert(0, system_message)

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": messages
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(OPENROUTER_BASE_URL, headers=headers, json=payload) as response:
            if response.status != 200:
                error_text = await response.text()
                raise Exception(f"OpenRouter API error: {response.status} - {error_text}")

            data = await response.json()
            return data["choices"][0]["message"]["content"]
