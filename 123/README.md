# AI Media Hub Telegram Bot

A comprehensive Telegram bot powered by Aiogram 3 that provides access to multiple AI models for text, image, video, and music generation.

## Features

- **Text Generation**: Chat with GPT-4o, Claude 3.5, and other LLMs with customizable AI specialist roles
- **Image Generation**: Create images using Flux, SDXL, and other models with various style options
- **Video Generation**: Generate short videos with Sora, Kling, and other video AI models
- **Music Generation**: Create music tracks with Suno, Udio, and other audio AI models
- **Multi-language Support**: Full Russian and English localization
- **User Profiles**: Personal cabinet with generation history and settings
- **Animated Progress Bars**: Beautiful colored progress indicators during generation

## Technology Stack

- Python 3.12+
- Aiogram 3.x (Telegram Bot Framework)
- Supabase (PostgreSQL Database)
- OpenRouter API (Text Generation)
- KIE API (Image/Video/Music Generation)
- aiohttp (Async HTTP Client)

## Project Structure

```
bot/
├── config.py                 # Configuration and environment variables
├── database/
│   └── db.py                # Supabase database client
├── handlers/
│   ├── start.py             # Start command and language selection
│   ├── text_ai.py           # Text generation handlers
│   ├── image_ai.py          # Image generation handlers
│   ├── video_ai.py          # Video generation handlers
│   ├── music_ai.py          # Music generation handlers
│   └── profile.py           # User profile and history
├── services/
│   ├── openrouter.py        # OpenRouter API integration
│   ├── kie_api.py           # KIE API integration
│   └── progressbar.py       # Progress bar animation system
├── utils/
│   ├── keyboards.py         # Inline keyboard builders
│   └── localization.py      # i18n system
└── locales/
    ├── ru.json              # Russian translations
    └── en.json              # English translations
main.py                       # Bot entry point
```

## Setup Instructions

### 1. Prerequisites

- Python 3.12 or higher
- A Telegram Bot Token (get from [@BotFather](https://t.me/BotFather))
- Supabase account and project
- OpenRouter API key
- KIE API key

### 2. Installation

```bash
# Install Python dependencies
pip install -r requirements.txt
```

### 3. Configuration

Update the `.env` file with your credentials:

```env
BOT_TOKEN=your_telegram_bot_token
SUPABASE_URL=your_supabase_url
SUPABASE_ANON_KEY=your_supabase_anon_key
OPENROUTER_API_KEY=your_openrouter_key
KIE_API_KEY=your_kie_api_key
```

### 4. Database Setup

The database schema has already been created in Supabase with the following tables:

- `users` - User profiles and preferences
- `dialog_history` - Text conversation history
- `generation_history` - Media generation history

All tables have Row Level Security (RLS) enabled with appropriate policies.

### 5. Running the Bot

```bash
python main.py
```

The bot will start polling for updates and respond to user commands.

## Usage

1. Start the bot with `/start`
2. Choose your preferred language (Russian or English)
3. Select a generation category from the main menu:
   - 💬 Text - Chat with AI models
   - 🖼 Images - Generate images
   - 🎬 Video - Create videos
   - 🎵 Music - Generate music tracks
   - 👤 Profile - View your settings and history

### Text Generation

- Choose from multiple LLM models (GPT-4o, Claude 3.5, Gemini 2.5)
- Select AI specialist roles (Programmer, Doctor, Teacher, etc.)
- Maintain conversation context within dialogs
- Finish dialogs to start fresh conversations

### Image Generation

- Select models (Flux, SDXL, Playground, etc.)
- Choose artistic styles (Realism, Anime, Cyberpunk, 3D, etc.)
- Enter text prompts to generate images
- View animated progress during generation

### Video Generation

- Choose video models (Sora, Kling, Runway, etc.)
- Set video length (5, 10, or 20 seconds)
- Select quality (SD, HD, Full HD)
- Generate short video clips from text descriptions

### Music Generation

- Select music models (Suno, Udio, MusicGen, etc.)
- Choose genres (Pop, Rock, Jazz, Electronic, etc.)
- Set track length (15, 30, or 60 seconds)
- Create original music from text prompts

## Features in Detail

### Progress Bar System

The bot features a unique animated progress bar that:
- Updates in real-time during generation
- Uses colored blocks (🟥🟨🟩) to show progress
- Displays percentage completion
- Provides visual feedback for long-running operations

### Multi-language Support

- Complete Russian and English translations
- User language preference saved to database
- Can be changed anytime from profile settings
- All UI elements and messages localized

### User Profiles

- View your Telegram ID and settings
- See current model selections for each category
- Access generation history (last 10 items)
- Clear history when needed
- Change interface language

### Conversation Management

- Active dialogs maintain context
- System prompts based on selected AI roles
- Messages stored in database
- Finish dialog to reset conversation

## API Integration

### OpenRouter

Used for text generation with support for:
- GPT-4o and GPT-4o-mini
- Claude 3.5 Sonnet
- Google Gemini 2.5

### KIE API

Used for media generation:
- Image generation (Flux, SDXL, etc.)
- Video generation (Sora, Kling, etc.)
- Music generation (Suno, Udio, etc.)

## Development Notes

- All handlers use Aiogram 3's FSM (Finite State Machine) for state management
- Database operations are asynchronous using aiohttp
- Progress bars run concurrently with API calls
- Inline keyboards are dynamically generated based on user language
- Error handling ensures graceful degradation

## Security

- Row Level Security enabled on all database tables
- API keys stored in environment variables
- User data isolated per Telegram ID
- No sensitive information logged

## License

This project is provided as-is for educational and development purposes.

## Support

For issues or questions about the bot implementation, refer to the technical documentation or contact the development team.
