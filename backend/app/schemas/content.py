from datetime import datetime

from pydantic import BaseModel


class ContentGenerate(BaseModel):
    brand_id: int
    product_id: int | None = None
    creator_profile_id: int | None = None
    content_type: str  # copy, image, video, script
    platform: str = "general"
    prompt: str | None = None
    language: str = "es"


class ContentResponse(BaseModel):
    id: int
    brand_id: int
    creator_profile_id: int | None
    product_id: int | None
    campaign_id: int | None
    content_type: str
    platform: str
    status: str
    prompt: str | None
    generated_text: str | None
    asset_url: str | None
    thumbnail_url: str | None
    credits_used: int
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
