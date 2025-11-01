import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY")
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
KIE_API_KEY = os.getenv("KIE_API_KEY")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in .env file")
if not SUPABASE_URL or not SUPABASE_ANON_KEY:
    raise ValueError("Supabase credentials are not set in .env file")
if not OPENROUTER_API_KEY:
    raise ValueError("OPENROUTER_API_KEY is not set in .env file")
if not KIE_API_KEY:
    raise ValueError("KIE_API_KEY is not set in .env file")

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1/chat/completions"
KIE_BASE_URL = "https://api.kie.ai"
