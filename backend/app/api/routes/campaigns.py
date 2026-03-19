from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.brand import Brand
from app.models.campaign import Campaign, CampaignStatus
from app.models.content import ContentStatus
from app.models.creator_profile import CreatorProfile
from app.models.product import Product
from app.models.user import User
from app.schemas.campaign import CampaignDetailResponse, CampaignGenerate, CampaignResponse
from app.services.pipeline_service import run_campaign
from app.services.video_service import check_video_status

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


@router.post("/generate", response_model=CampaignResponse, status_code=201)
async def generate_campaign(
    data: CampaignGenerate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Generate a full campaign: script + video + images + copy."""
    brand = db.query(Brand).filter(Brand.id == data.brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    profile = db.query(CreatorProfile).filter(
        CreatorProfile.id == data.creator_profile_id,
        CreatorProfile.user_id == user.id,
    ).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Creator profile not found")

    if not profile.heygen_avatar_id:
        raise HTTPException(status_code=400, detail="Creator profile needs a trained avatar")

    product = None
    if data.product_id:
        product = db.query(Product).filter(
            Product.id == data.product_id, Product.brand_id == brand.id
        ).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")

    # Estimate cost: script(2) + video(20) + 2 images(10) + copy(1) = 33
    estimated_cost = 33
    if user.credits < estimated_cost:
        raise HTTPException(status_code=402, detail=f"Insufficient credits. Need ~{estimated_cost}, have {user.credits}")

    campaign = Campaign(
        brand_id=brand.id,
        product_id=data.product_id,
        creator_profile_id=profile.id,
        platform=data.platform,
        language=data.language,
        custom_prompt=data.custom_prompt,
        status=CampaignStatus.PENDING.value,
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    campaign = await run_campaign(campaign, brand, product, profile, user, db)

    return campaign


@router.get("/", response_model=list[CampaignResponse])
def list_campaigns(
    brand_id: int | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = (
        db.query(Campaign)
        .join(Brand)
        .filter(Brand.owner_id == user.id)
    )
    if brand_id:
        query = query.filter(Campaign.brand_id == brand_id)
    return query.order_by(Campaign.created_at.desc()).limit(50).all()


@router.get("/{campaign_id}", response_model=CampaignDetailResponse)
def get_campaign(
    campaign_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    campaign = (
        db.query(Campaign)
        .join(Brand)
        .filter(Campaign.id == campaign_id, Brand.owner_id == user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


@router.get("/{campaign_id}/status")
async def get_campaign_status(
    campaign_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Poll campaign status and check pending videos."""
    campaign = (
        db.query(Campaign)
        .join(Brand)
        .filter(Campaign.id == campaign_id, Brand.owner_id == user.id)
        .first()
    )
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Check if any videos are still generating
    for content in campaign.contents:
        if content.content_type == "video" and content.status == ContentStatus.GENERATING.value:
            if content.asset_url:
                try:
                    result = await check_video_status(content.asset_url)
                    data = result.get("data", {})
                    heygen_status = data.get("status")
                    if heygen_status == "completed":
                        content.status = ContentStatus.COMPLETED.value
                        content.asset_url = data.get("video_url")
                        content.thumbnail_url = data.get("thumbnail_url")
                    elif heygen_status == "failed":
                        content.status = ContentStatus.FAILED.value
                except Exception:
                    pass

    # Update campaign status based on content statuses
    statuses = [c.status for c in campaign.contents]
    if all(s == ContentStatus.COMPLETED.value for s in statuses):
        campaign.status = CampaignStatus.COMPLETED.value
    elif any(s == ContentStatus.GENERATING.value for s in statuses):
        campaign.status = CampaignStatus.GENERATING.value
    elif any(s == ContentStatus.FAILED.value for s in statuses):
        campaign.status = CampaignStatus.PARTIAL.value

    db.commit()

    return {
        "status": campaign.status,
        "contents": [
            {
                "id": c.id,
                "type": c.content_type,
                "status": c.status,
                "asset_url": c.asset_url,
            }
            for c in campaign.contents
        ],
    }
