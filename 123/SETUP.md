# Quick Setup Guide

## Prerequisites

Before running the bot, ensure you have:

1. **Python 3.12+** installed on your system
2. **Telegram Bot Token** from [@BotFather](https://t.me/BotFather)
3. **Supabase** credentials (already configured in .env)
4. **API Keys** for OpenRouter and KIE

## Step-by-Step Setup

### 1. Get a Telegram Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the token provided by BotFather

### 2. Configure Environment Variables

Edit the `.env` file and replace `your_bot_token_here` with your actual bot token:

```env
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

The other credentials (Supabase, OpenRouter, KIE) are already configured.

### 3. Install Python Dependencies

```bash
# Create a virtual environment (recommended)
python3 -m venv venv

# Activate the virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Verify Database Setup

The database schema has already been created in Supabase. You can verify by checking:
- Tables: `users`, `dialog_history`, `generation_history`
- All tables have Row Level Security enabled

### 5. Run the Bot

```bash
python main.py
```

Or use the startup script (Linux/Mac):

```bash
chmod +x start.sh
./start.sh
```

### 6. Test the Bot

1. Open Telegram and find your bot (search for the username you chose)
2. Send `/start` command
3. Choose your language (Russian or English)
4. Explore the features!

## Bot Commands

- `/start` - Start the bot and show main menu

## Bot Features

### Main Menu Options

1. **💬 Text** - Chat with AI models (GPT-4o, Claude 3.5, etc.)
2. **🖼 Images** - Generate images with Flux, SDXL, and other models
3. **🎬 Video** - Create short videos with Sora, Kling, etc.
4. **🎵 Music** - Generate music with Suno, Udio, etc.
5. **👤 Profile** - View settings and generation history

### Text Generation Features

- Multiple LLM models to choose from
- AI specialist roles (Programmer, Doctor, Teacher, etc.)
- Conversation context maintained within dialogs
- Easy dialog management

### Media Generation Features

- Model selection for each category
- Style/genre customization
- Animated progress bars during generation
- Generation history tracking

## Troubleshooting

### Bot doesn't respond

1. Check that BOT_TOKEN is correctly set in .env
2. Verify Python dependencies are installed
3. Check console for error messages
4. Ensure Supabase credentials are correct

### Import errors

Make sure you're in the virtual environment and all dependencies are installed:

```bash
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Database connection errors

1. Verify SUPABASE_URL and SUPABASE_ANON_KEY in .env
2. Check that the Supabase project is active
3. Ensure database migration was successful

### API errors

- **OpenRouter**: Verify OPENROUTER_API_KEY is valid
- **KIE**: Verify KIE_API_KEY is valid and has sufficient credits

## Project Structure

```
project/
├── main.py                   # Bot entry point
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (configure this!)
├── start.sh                  # Startup script
├── README.md                 # Full documentation
└── bot/
    ├── config.py            # Configuration loader
    ├── database/
    │   └── db.py           # Database client
    ├── handlers/           # Bot command handlers
    ├── services/           # API integrations
    ├── utils/              # Utilities and keyboards
    └── locales/            # Translations (RU/EN)
```

## Next Steps

After successfully running the bot:

1. Test all features (text, image, video, music generation)
2. Try different AI models and settings
3. Check your generation history in the profile
4. Experiment with different AI specialist roles
5. Test language switching

## Support

For detailed information about the bot's architecture and features, see [README.md](README.md).

## Development

To modify the bot:

1. Handlers are in `bot/handlers/`
2. API integrations are in `bot/services/`
3. Translations are in `bot/locales/`
4. Database schema can be viewed in Supabase

Happy bot building! 🤖
