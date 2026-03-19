import httpx

from app.core.config import settings

HEYGEN_BASE_URL = "https://api.heygen.com"


async def create_voice_clone(
    audio_url: str,
    voice_name: str,
) -> dict:
    """Create a voice clone using HeyGen's voice cloning API.

    Audio should be 1-5 minutes of clear speech, minimal background noise.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HEYGEN_BASE_URL}/v1/voice.clone",
            headers={
                "X-Api-Key": settings.HEYGEN_API_KEY,
                "Content-Type": "application/json",
            },
            json={
                "name": voice_name,
                "sample_url": audio_url,
            },
            timeout=120.0,
        )
        response.raise_for_status()
        return response.json()


async def check_voice_status(voice_id: str) -> dict:
    """Check the status of a voice clone."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HEYGEN_BASE_URL}/v1/voice/{voice_id}",
            headers={"X-Api-Key": settings.HEYGEN_API_KEY},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()


async def list_voices() -> dict:
    """List all available voices including clones."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HEYGEN_BASE_URL}/v1/voice.list",
            headers={"X-Api-Key": settings.HEYGEN_API_KEY},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()
