"""
Test script to verify kie_api can be imported and basic functions work.
Run this from the project root directory.
"""
import asyncio
from bot.services.kie_api import generate_music, generate_image, generate_video

async def test_functions():
    print("Testing generate_music():")
    music_result = await generate_music("test music")
    print(f"Result: {music_result}")
    
    print("\nTesting generate_image():")
    image_result = await generate_image("test image")
    print(f"Result: {image_result}")
    
    print("\nTesting generate_video() - this will just test initialization:")
    try:
        video_result = await generate_video("test video")
        print(f"Video generation started: {video_result}")
    except Exception as e:
        print(f"Video generation error (expected if API keys not set): {e}")

if __name__ == "__main__":
    asyncio.run(test_functions())
