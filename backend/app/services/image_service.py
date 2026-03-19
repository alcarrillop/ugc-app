import replicate

from app.core.config import settings

replicate_client = replicate.Client(api_token=settings.REPLICATE_API_TOKEN)


async def generate_image(
    prompt: str,
    avatar_lora_id: str | None = None,
    lora_trigger_word: str | None = None,
    aspect_ratio: str = "1:1",
    num_outputs: int = 1,
) -> list[str]:
    """Generate UGC-style images using Flux via Replicate."""
    # If LoRA trigger word provided, prepend it to the prompt
    if lora_trigger_word and avatar_lora_id:
        prompt = f"a photo of {lora_trigger_word}, {prompt}"

    model_input = {
        "prompt": prompt,
        "aspect_ratio": aspect_ratio,
        "num_outputs": num_outputs,
        "output_format": "webp",
        "output_quality": 90,
    }

    if avatar_lora_id:
        # Use Flux Dev with LoRA for consistent creator likeness
        output = replicate_client.run(
            "lucataco/flux-dev-lora:091495765fa5ef2725a175a57b276ec30dc9d39c22d30571f892571c71f966d8",
            input={
                **model_input,
                "hf_lora": avatar_lora_id,
                "lora_scale": 0.8,
            },
        )
    else:
        # Use Flux Schnell for fast generation without specific avatar
        output = replicate_client.run(
            "black-forest-labs/flux-schnell",
            input=model_input,
        )

    return [str(url) for url in output]


async def generate_product_image(
    product_image_url: str,
    scene_prompt: str,
    avatar_lora_id: str | None = None,
) -> list[str]:
    """Generate product lifestyle shots using Flux Fill (inpainting)."""
    model_input = {
        "image": product_image_url,
        "prompt": scene_prompt,
        "output_format": "webp",
        "output_quality": 90,
    }

    output = replicate_client.run(
        "black-forest-labs/flux-fill-pro",
        input=model_input,
    )

    return [str(url) for url in output]


def build_image_prompt(
    brand_name: str,
    product_name: str | None,
    product_description: str | None,
    avatar_description: str | None,
    platform: str,
    style: str = "casual",
) -> str:
    """Build a detailed prompt for UGC-style image generation."""
    parts = [
        "Professional UGC-style photo, shot on iPhone, natural lighting,",
        "authentic social media aesthetic,",
    ]

    if avatar_description:
        parts.append(f"featuring {avatar_description},")

    if product_name:
        parts.append(f"holding/showing {product_name} by {brand_name},")
        if product_description:
            parts.append(f"({product_description}),")

    style_map = {
        "casual": "casual home setting, relaxed vibe, warm tones",
        "professional": "clean modern background, well-lit, minimal aesthetic",
        "energetic": "bright colors, outdoor setting, dynamic pose",
        "minimalist": "white background, clean composition, product focus",
    }
    parts.append(style_map.get(style, style_map["casual"]))

    platform_aspect = {
        "instagram": "square composition",
        "tiktok": "vertical composition 9:16",
        "youtube_shorts": "vertical composition 9:16",
        "facebook": "landscape composition 16:9",
        "twitter": "landscape composition 16:9",
    }
    if platform in platform_aspect:
        parts.append(f", {platform_aspect[platform]}")

    return " ".join(parts)
