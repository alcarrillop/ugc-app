import asyncio
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.campaign import Campaign, CampaignStatus
from app.models.content import Content, ContentStatus, ContentType
from app.models.creator_profile import CreatorProfile
from app.models.brand import Brand
from app.models.product import Product
from app.models.user import User
from app.services.copy_service import generate_copy, generate_script
from app.services.image_service import build_image_prompt, generate_image
from app.services.video_service import create_avatar_video

CREDIT_COSTS = {
    "copy": 1,
    "script": 2,
    "image": 5,
    "video": 20,
}


async def run_campaign(
    campaign: Campaign,
    brand: Brand,
    product: Product | None,
    profile: CreatorProfile,
    user: User,
    db: Session,
) -> Campaign:
    """Orchestrate a full campaign: script -> video + images + copy concurrently."""
    campaign.status = CampaignStatus.GENERATING.value
    db.commit()

    total_credits = 0

    try:
        # Step 1: Generate script
        script_text = await generate_script(
            brand_name=brand.name,
            brand_tone=brand.tone,
            brand_guidelines=brand.brand_guidelines,
            product_name=product.name if product else None,
            product_description=product.description if product else None,
            product_features=product.key_features if product else None,
            platform=campaign.platform,
            language=campaign.language,
            custom_prompt=campaign.custom_prompt,
        )

        script_content = Content(
            brand_id=brand.id,
            creator_profile_id=profile.id,
            product_id=product.id if product else None,
            campaign_id=campaign.id,
            content_type=ContentType.SCRIPT.value,
            platform=campaign.platform,
            status=ContentStatus.COMPLETED.value,
            generated_text=script_text,
            credits_used=CREDIT_COSTS["script"],
            completed_at=datetime.now(timezone.utc),
        )
        db.add(script_content)
        total_credits += CREDIT_COSTS["script"]
        db.commit()

        # Step 2: Run video, images, and copy concurrently
        results = await asyncio.gather(
            _generate_video(campaign, brand, product, profile, script_text, db),
            _generate_images(campaign, brand, product, profile, db),
            _generate_copy(campaign, brand, product, db),
            return_exceptions=True,
        )

        # Process results
        all_succeeded = True
        for result in results:
            if isinstance(result, Exception):
                all_succeeded = False
            elif isinstance(result, int):
                total_credits += result

        campaign.total_credits_used = total_credits
        user.credits -= total_credits

        if all_succeeded:
            campaign.status = CampaignStatus.COMPLETED.value
        else:
            campaign.status = CampaignStatus.PARTIAL.value
        campaign.completed_at = datetime.now(timezone.utc)

    except Exception:
        campaign.status = CampaignStatus.FAILED.value
        campaign.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(campaign)
    return campaign


async def _generate_video(
    campaign: Campaign,
    brand: Brand,
    product: Product | None,
    profile: CreatorProfile,
    script_text: str,
    db: Session,
) -> int:
    """Generate avatar video. Returns credits used."""
    if not profile.heygen_avatar_id:
        raise ValueError("Creator profile has no HeyGen avatar ID")

    content = Content(
        brand_id=brand.id,
        creator_profile_id=profile.id,
        product_id=product.id if product else None,
        campaign_id=campaign.id,
        content_type=ContentType.VIDEO.value,
        platform=campaign.platform,
        status=ContentStatus.GENERATING.value,
        generated_text=script_text,
        prompt=script_text,
        credits_used=CREDIT_COSTS["video"],
    )
    db.add(content)
    db.commit()
    db.refresh(content)

    try:
        result = await create_avatar_video(
            script=script_text,
            avatar_id=profile.heygen_avatar_id,
            voice_id=profile.voice_id,
            language=campaign.language,
        )
        content.asset_url = result.get("data", {}).get("video_id")
        # Status stays GENERATING — video takes time, polled via /video-status
        db.commit()
    except Exception as e:
        content.status = ContentStatus.FAILED.value
        db.commit()
        raise e

    return CREDIT_COSTS["video"]


async def _generate_images(
    campaign: Campaign,
    brand: Brand,
    product: Product | None,
    profile: CreatorProfile,
    db: Session,
    count: int = 2,
) -> int:
    """Generate product/lifestyle images. Returns credits used."""
    credits = 0

    for i in range(count):
        prompt = build_image_prompt(
            brand_name=brand.name,
            product_name=product.name if product else None,
            product_description=product.description if product else None,
            avatar_description=profile.physical_description,
            platform=campaign.platform,
        )
        if campaign.custom_prompt:
            prompt += f" {campaign.custom_prompt}"

        content = Content(
            brand_id=brand.id,
            creator_profile_id=profile.id,
            product_id=product.id if product else None,
            campaign_id=campaign.id,
            content_type=ContentType.IMAGE.value,
            platform=campaign.platform,
            status=ContentStatus.GENERATING.value,
            prompt=prompt,
            credits_used=CREDIT_COSTS["image"],
        )
        db.add(content)
        db.commit()
        db.refresh(content)

        try:
            urls = await generate_image(
                prompt=prompt,
                avatar_lora_id=profile.lora_model_id,
                lora_trigger_word=profile.lora_trigger_word,
            )
            content.asset_url = urls[0] if urls else None
            content.status = ContentStatus.COMPLETED.value
            content.completed_at = datetime.now(timezone.utc)
        except Exception:
            content.status = ContentStatus.FAILED.value

        credits += CREDIT_COSTS["image"]
        db.commit()

    return credits


async def _generate_copy(
    campaign: Campaign,
    brand: Brand,
    product: Product | None,
    db: Session,
) -> int:
    """Generate social media copy. Returns credits used."""
    content = Content(
        brand_id=brand.id,
        product_id=product.id if product else None,
        campaign_id=campaign.id,
        content_type=ContentType.COPY.value,
        platform=campaign.platform,
        status=ContentStatus.GENERATING.value,
        credits_used=CREDIT_COSTS["copy"],
    )
    db.add(content)
    db.commit()
    db.refresh(content)

    try:
        text = await generate_copy(
            brand_name=brand.name,
            brand_tone=brand.tone,
            brand_guidelines=brand.brand_guidelines,
            product_name=product.name if product else None,
            product_description=product.description if product else None,
            product_features=product.key_features if product else None,
            platform=campaign.platform,
            language=campaign.language,
        )
        content.generated_text = text
        content.status = ContentStatus.COMPLETED.value
        content.completed_at = datetime.now(timezone.utc)
    except Exception:
        content.status = ContentStatus.FAILED.value

    db.commit()
    return CREDIT_COSTS["copy"]
