import httpx

from app.core.config import settings

HEYGEN_BASE_URL = "https://api.heygen.com"

# Camila Vega - Excited: natural, enthusiastic, great for Spanish UGC
DEFAULT_VOICE_ES = "e85822bd14e144e8b6fe73da2fb1085c"
DEFAULT_VOICE_EN = "en_us_001"


async def create_avatar_video(
    script: str,
    avatar_id: str,
    voice_id: str | None = None,
    language: str = "es",
    aspect_ratio: str = "9:16",
) -> dict:
    """Create a talking-head video using HeyGen API."""
    if voice_id is None:
        voice_id = DEFAULT_VOICE_ES if language == "es" else DEFAULT_VOICE_EN

    # Extract only spoken text from script (remove stage directions)
    clean_script = _extract_spoken_text(script)

    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{HEYGEN_BASE_URL}/v2/video/generate",
            headers={
                "X-Api-Key": settings.HEYGEN_API_KEY,
                "Content-Type": "application/json",
            },
            json={
                "video_inputs": [
                    {
                        "character": {
                            "type": "avatar",
                            "avatar_id": avatar_id,
                            "avatar_style": "normal",
                        },
                        "voice": {
                            "type": "text",
                            "input_text": clean_script,
                            "voice_id": voice_id,
                        },
                    }
                ],
                "dimension": _get_dimension(aspect_ratio),
            },
            timeout=60.0,
        )
        response.raise_for_status()
        return response.json()


async def check_video_status(video_id: str) -> dict:
    """Check the status of a HeyGen video generation job."""
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{HEYGEN_BASE_URL}/v1/video_status.get",
            headers={"X-Api-Key": settings.HEYGEN_API_KEY},
            params={"video_id": video_id},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()


def _extract_spoken_text(script: str) -> str:
    """Extract only the spoken text from a formatted UGC script."""
    lines = script.split("\n")
    spoken_parts = []
    for line in lines:
        line = line.strip()
        # Skip stage directions and headers
        if not line or line.startswith("[") or line.startswith("HOOK") or \
           line.startswith("PROBLEMA") or line.startswith("DESCUBRIMIENTO") or \
           line.startswith("PRUEBA") or line.startswith("CTA") or \
           line.startswith("("):
            continue
        # Remove surrounding quotes
        if line.startswith('"') and line.endswith('"'):
            line = line[1:-1]
        elif line.startswith('"'):
            line = line[1:]
        if line:
            spoken_parts.append(line)
    return " ".join(spoken_parts)


def _get_dimension(aspect_ratio: str) -> dict:
    dimensions = {
        "9:16": {"width": 1080, "height": 1920},
        "16:9": {"width": 1920, "height": 1080},
        "1:1": {"width": 1080, "height": 1080},
    }
    return dimensions.get(aspect_ratio, dimensions["9:16"])
