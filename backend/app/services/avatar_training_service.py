import httpx

from app.core.config import settings

HEYGEN_BASE_URL = "https://api.heygen.com"


async def create_instant_avatar(
    training_video_url: str,
    avatar_name: str,
) -> dict:
    """Create a HeyGen Instant Avatar from a training video.

    The training video should be 2-5 minutes of the person talking
    directly to camera with good lighting and clear audio.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HEYGEN_BASE_URL}/v2/photo_avatar",
            headers={
                "X-Api-Key": settings.HEYGEN_API_KEY,
                "Content-Type": "application/json",
            },
            json={
                "name": avatar_name,
                "image_url": training_video_url,
            },
            timeout=120.0,
        )
        response.raise_for_status()
        return response.json()


async def check_avatar_training_status(avatar_id: str) -> dict:
    """Check the training status of a HeyGen avatar."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HEYGEN_BASE_URL}/v2/photo_avatar/{avatar_id}",
            headers={"X-Api-Key": settings.HEYGEN_API_KEY},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()


async def list_custom_avatars() -> dict:
    """List all custom avatars created in HeyGen."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HEYGEN_BASE_URL}/v2/avatars",
            headers={"X-Api-Key": settings.HEYGEN_API_KEY},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()
