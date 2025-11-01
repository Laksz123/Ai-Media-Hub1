"""
Test script to verify video generation with KIE API.
"""
import asyncio
import logging
from bot.services.kie_api import generate_video

# Configure root logger
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

async def test_video_generation():
    print("Testing video generation...")
    
    # Test with a simple prompt
    prompt = "A beautiful sunset over mountains"
    print(f"\nGenerating video with prompt: {prompt}")
    
    try:
        result = await generate_video(
            prompt=prompt,
            model="wan/2-2-a14b-text-to-video-turbo",
            aspect_ratio="16:9",
            resolution="720p"
        )
        
        if result.startswith("ERROR:"):
            print(f"❌ Error: {result}")
        else:
            print(f"✅ Success! Video URL: {result}")
            
    except Exception as e:
        print(f"❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("Starting video generation test...")
    asyncio.run(test_video_generation())
