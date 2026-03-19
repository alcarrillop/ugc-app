from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.brand import Brand
from app.models.content import Content, ContentStatus, ContentType
from app.models.creator_profile import CreatorProfile
from app.models.product import Product
from app.models.user import User
from app.schemas.content import ContentGenerate, ContentResponse
from app.services.copy_service import generate_caption_batch, generate_copy, generate_script
from app.services.image_service import build_image_prompt, generate_image
from app.services.video_service import check_video_status, create_avatar_video

router = APIRouter(prefix="/content", tags=["content"])

CREDIT_COSTS = {
    "copy": 1,
    "script": 2,
    "image": 5,
    "video": 20,
}


@router.post("/generate", response_model=ContentResponse, status_code=201)
async def generate_content(
    data: ContentGenerate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Validate brand ownership
    brand = db.query(Brand).filter(Brand.id == data.brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    # Check credits
    cost = CREDIT_COSTS.get(data.content_type, 1)
    if user.credits < cost:
        raise HTTPException(status_code=402, detail="Insufficient credits")

    # Get product and creator profile if specified
    product = None
    if data.product_id:
        product = db.query(Product).filter(
            Product.id == data.product_id, Product.brand_id == brand.id
        ).first()

    profile = None
    if data.creator_profile_id:
        profile = db.query(CreatorProfile).filter(
            CreatorProfile.id == data.creator_profile_id,
            CreatorProfile.user_id == user.id,
        ).first()

    # Create content record
    content = Content(
        brand_id=brand.id,
        creator_profile_id=data.creator_profile_id,
        product_id=data.product_id,
        content_type=ContentType(data.content_type),
        platform=data.platform,
        status=ContentStatus.GENERATING,
        prompt=data.prompt,
        credits_used=cost,
    )
    db.add(content)
    user.credits -= cost
    db.commit()
    db.refresh(content)

    try:
        if data.content_type == "copy":
            text = await generate_copy(
                brand_name=brand.name,
                brand_tone=brand.tone,
                brand_guidelines=brand.brand_guidelines,
                product_name=product.name if product else None,
                product_description=product.description if product else None,
                product_features=product.key_features if product else None,
                platform=data.platform,
                language=data.language,
                custom_prompt=data.prompt,
            )
            content.generated_text = text
            content.status = ContentStatus.COMPLETED
            content.completed_at = datetime.now(timezone.utc)

        elif data.content_type == "script":
            text = await generate_script(
                brand_name=brand.name,
                brand_tone=brand.tone,
                brand_guidelines=brand.brand_guidelines,
                product_name=product.name if product else None,
                product_description=product.description if product else None,
                product_features=product.key_features if product else None,
                platform=data.platform,
                language=data.language,
                custom_prompt=data.prompt,
            )
            content.generated_text = text
            content.status = ContentStatus.COMPLETED
            content.completed_at = datetime.now(timezone.utc)

        elif data.content_type == "image":
            prompt = build_image_prompt(
                brand_name=brand.name,
                product_name=product.name if product else None,
                product_description=product.description if product else None,
                avatar_description=profile.physical_description if profile else None,
                platform=data.platform,
            )
            if data.prompt:
                prompt += f" {data.prompt}"
            urls = await generate_image(
                prompt=prompt,
                avatar_lora_id=profile.lora_model_id if profile else None,
                lora_trigger_word=profile.lora_trigger_word if profile else None,
            )
            content.asset_url = urls[0] if urls else None
            content.status = ContentStatus.COMPLETED
            content.completed_at = datetime.now(timezone.utc)

        elif data.content_type == "video":
            if not profile or not profile.heygen_avatar_id:
                raise HTTPException(
                    status_code=400,
                    detail="Creator profile with HeyGen avatar required for video",
                )

            script_text = data.prompt
            if not script_text:
                script_text = await generate_script(
                    brand_name=brand.name,
                    brand_tone=brand.tone,
                    brand_guidelines=brand.brand_guidelines,
                    product_name=product.name if product else None,
                    product_description=product.description if product else None,
                    product_features=product.key_features if product else None,
                    platform=data.platform,
                    language=data.language,
                )

            result = await create_avatar_video(
                script=script_text,
                avatar_id=profile.heygen_avatar_id,
                voice_id=profile.voice_id,
                language=data.language,
            )
            content.generated_text = script_text
            content.asset_url = result.get("data", {}).get("video_id")
            content.status = ContentStatus.GENERATING  # Video takes time
            content.prompt = script_text

        db.commit()
        db.refresh(content)

    except HTTPException:
        raise
    except Exception as e:
        content.status = ContentStatus.FAILED
        user.credits += cost  # Refund on failure
        db.commit()
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")

    return content


@router.get("/", response_model=list[ContentResponse])
def list_content(
    brand_id: int | None = None,
    content_type: str | None = None,
    campaign_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Content)
        .join(Brand)
        .filter(Brand.owner_id == user.id)
    )
    if brand_id:
        query = query.filter(Content.brand_id == brand_id)
    if content_type:
        query = query.filter(Content.content_type == content_type)
    if campaign_id:
        query = query.filter(Content.campaign_id == campaign_id)

    return query.order_by(Content.created_at.desc()).limit(50).all()


@router.get("/{content_id}", response_model=ContentResponse)
def get_content(
    content_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    content = (
        db.query(Content)
        .join(Brand)
        .filter(Content.id == content_id, Brand.owner_id == user.id)
        .first()
    )
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    return content


@router.post("/generate-batch", response_model=list[ContentResponse], status_code=201)
async def generate_captions_batch(
    brand_id: int,
    platform: str = "instagram",
    language: str = "es",
    count: int = 5,
    product_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate multiple caption variations at once using GPT-4o-mini."""
    brand = db.query(Brand).filter(Brand.id == brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    cost = count  # 1 credit per caption
    if user.credits < cost:
        raise HTTPException(status_code=402, detail="Insufficient credits")

    product = None
    if product_id:
        product = db.query(Product).filter(
            Product.id == product_id, Product.brand_id == brand.id
        ).first()

    text = await generate_caption_batch(
        brand_name=brand.name,
        product_name=product.name if product else None,
        platform=platform,
        language=language,
        count=count,
    )

    content = Content(
        brand_id=brand.id,
        product_id=product_id,
        content_type=ContentType.COPY,
        platform=platform,
        status=ContentStatus.COMPLETED,
        generated_text=text,
        credits_used=cost,
        completed_at=datetime.now(timezone.utc),
    )
    db.add(content)
    user.credits -= cost
    db.commit()
    db.refresh(content)

    return [content]


@router.get("/{content_id}/video-status")
async def get_video_status(
    content_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Poll HeyGen for video generation status and update when ready."""
    content = (
        db.query(Content)
        .join(Brand)
        .filter(Content.id == content_id, Brand.owner_id == user.id)
        .first()
    )
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    if content.content_type != "video":
        raise HTTPException(status_code=400, detail="Not a video content")
    if not content.asset_url:
        raise HTTPException(status_code=400, detail="No video ID found")

    # If already completed, return cached result
    if content.status == ContentStatus.COMPLETED.value:
        return {"status": "completed", "video_url": content.asset_url}

    result = await check_video_status(content.asset_url)
    data = result.get("data", {})
    heygen_status = data.get("status")

    if heygen_status == "completed":
        content.status = ContentStatus.COMPLETED.value
        content.asset_url = data.get("video_url")
        content.thumbnail_url = data.get("thumbnail_url")
        content.completed_at = datetime.now(timezone.utc)
        db.commit()
        return {"status": "completed", "video_url": content.asset_url, "thumbnail_url": content.thumbnail_url}
    elif heygen_status == "failed":
        content.status = ContentStatus.FAILED.value
        user.credits += content.credits_used
        db.commit()
        return {"status": "failed", "error": data.get("error")}
    else:
        return {"status": "processing"}
