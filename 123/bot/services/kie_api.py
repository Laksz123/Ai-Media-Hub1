import aiohttp
import logging
import os
import sys
from typing import Any, Dict, Optional, List

# Add the project root to Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import the config
from bot.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL

# Configure logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)  # Set to INFO to reduce debug noise

# Create console handler with a higher log level
ch = logging.StreamHandler()
ch.setLevel(logging.INFO)

# Create formatter and add it to the handlers
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
ch.setFormatter(formatter)

# Add the handlers to the logger
if not logger.handlers:
    logger.addHandler(ch)

# Image generation settings
DEFAULT_IMAGE_SIZE = "1024x1024"
DEFAULT_IMAGE_MODEL = "openai/dall-e-3"
DEFAULT_IMAGE_STYLE = "vivid"
DEFAULT_IMAGE_QUALITY = "hd"

# Video generation is currently in development
VIDEO_GEN_MESSAGE = "🎥 Video generation is currently in development. Please check back later!"

# Available video models (for UI/UX purposes)
VIDEO_MODELS = [
    "wan/2-2-a14b-text-to-video-turbo",
    "wan/2-5-image-to-video",
    "wan/2-2-text-to-video"
]

# Video generation parameters (for UI/UX purposes)
VIDEO_ASPECT_RATIOS = ["16:9", "9:16"]
VIDEO_RESOLUTIONS = ["480p", "580p", "720p"]
VIDEO_ACCELERATION_OPTIONS = ["none", "regular"]

# Image generation function
async def generate_image(
    prompt: str,
    model: str = DEFAULT_IMAGE_MODEL,
    size: str = DEFAULT_IMAGE_SIZE,
    style: Optional[str] = None,
    quality: str = DEFAULT_IMAGE_QUALITY
) -> str:
    """
    Generate an image using the specified model via OpenRouter
    
    Args:
        prompt: Text description of the image to generate
        model: Model to use (default: "openai/dall-e-3")
        size: Image size in format "WxH" (e.g., "1024x1024")
        style: Optional style for the image
        quality: Image quality (e.g., "standard", "hd")
        
    Returns:
        str: URL of the generated image or error message starting with "ERROR:"
    """
    if not OPENROUTER_API_KEY:
        return "ERROR: OPENROUTER_API_KEY is not configured"
    
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://your-site.com",
        "X-Title": "AI Bot"
    }
    
    # Prepare the prompt with style if provided
    full_prompt = f"{prompt}, {style}" if style and style.lower() != "none" else prompt
    
    # Prepare the request payload
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": full_prompt},
                    {"type": "image_url", "image_url": {"url": ""}}
                ]
            }
        ],
        "max_tokens": 1000
    }
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{OPENROUTER_BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=60)
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    
                    # Extract image URL from response
                    if "choices" in result and len(result["choices"]) > 0:
                        choice = result["choices"][0]
                        if "message" in choice and "content" in choice["message"]:
                            content = choice["message"]["content"]
                            if isinstance(content, str) and content.startswith("http"):
                                return content
                            elif isinstance(content, list) and len(content) > 0:
                                for item in content:
                                    if isinstance(item, dict) and "image_url" in item and "url" in item["image_url"]:
                                        return item["image_url"]["url"]
                    
                    # If we couldn't extract the URL, return the full response for debugging
                    return f"ERROR: Could not extract image URL from response: {result}"
                else:
                    error_text = await response.text()
                    return f"ERROR: API returned status {response.status}: {error_text}"
    except Exception as e:
        return f"ERROR: Failed to generate image: {str(e)}"

# Video generation placeholder
def get_video_models() -> list:
    """Return list of available video models"""
    return VIDEO_MODELS

def get_video_aspect_ratios() -> list:
    """Return list of available aspect ratios"""
    return VIDEO_ASPECT_RATIOS

def get_video_resolutions() -> list:
    """Return list of available resolutions"""
    return VIDEO_RESOLUTIONS

def get_video_acceleration_options() -> list:
    """Return list of acceleration options"""
    return VIDEO_ACCELERATION_OPTIONS

async def generate_video(
    prompt: str,
    model: str = "wan/2-2-a14b-text-to-video-turbo",
    aspect_ratio: str = "16:9",
    resolution: str = "720p",
    enable_prompt_expansion: bool = False,
    seed: int = 0,
    acceleration: str = "none",
    call_back_url: Optional[str] = None
) -> str:
    """
    Placeholder for video generation functionality
    
    Args:
        prompt: Text prompt for video generation (unused)
        model: Model to use (unused)
        aspect_ratio: Aspect ratio (unused)
        resolution: Video resolution (unused)
        enable_prompt_expansion: Whether to expand the prompt (unused)
        seed: Random seed (unused)
        acceleration: Acceleration level (unused)
        call_back_url: Optional callback URL (unused)
        
    Returns:
        str: Message indicating the feature is in development
    """
    logger.info("Video generation requested (feature in development)")
    logger.debug(f"Prompt: {prompt}, Model: {model}, Resolution: {resolution}")
    return VIDEO_GEN_MESSAGE

# Music generation placeholder
async def generate_music(prompt: str, model: str = "suno", genre: Optional[str] = None, length: int = 30) -> str:
    """
    Placeholder for music generation functionality
    
    Args:
        prompt: Text description of the music to generate (unused)
        model: Music generation model (unused)
        genre: Music genre (unused)
        length: Length of the music in seconds (unused)
        
    Returns:
        str: Message indicating the feature is in development
    """
    logger.info("Music generation requested (feature in development)")
    return "🎵 Music generation is currently in development. Please check back later!"