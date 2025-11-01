"""
Test script to verify environment variables are loaded correctly.
"""
import os
from dotenv import load_dotenv

print("Checking environment variables...\n")

# Load environment variables
load_dotenv()

# List of required environment variables
required_vars = [
    "BOT_TOKEN",
    "SUPABASE_URL",
    "SUPABASE_ANON_KEY",
    "OPENROUTER_API_KEY",
    "KIE_API_KEY"
]

# Check each variable
all_good = True
for var in required_vars:
    value = os.getenv(var)
    if value:
        print(f"✅ {var} is set")
        if var.endswith("_KEY") or var == "BOT_TOKEN":
            # Show first and last 4 characters of sensitive values
            print(f"   Value: {value[:4]}...{value[-4:] if len(value) > 8 else ''}")
    else:
        print(f"❌ {var} is NOT set")
        all_good = False
    print()

if all_good:
    print("✅ All required environment variables are set!")
else:
    print("❌ Some required environment variables are missing!")
