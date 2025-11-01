#!/bin/bash

echo "🤖 Starting AI Media Hub Telegram Bot..."

if [ ! -f ".env" ]; then
    echo "❌ Error: .env file not found!"
    echo "Please copy .env.example to .env and fill in your credentials."
    exit 1
fi

if ! grep -q "BOT_TOKEN=your_bot_token_here" .env; then
    echo "✅ Environment configured"
else
    echo "⚠️  Warning: BOT_TOKEN not configured in .env"
    echo "Please set your Telegram Bot Token in the .env file"
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    exit 1
fi

echo "📦 Checking dependencies..."
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate

echo "Installing/updating requirements..."
pip install -q -r requirements.txt

echo "🚀 Starting bot..."
python main.py
