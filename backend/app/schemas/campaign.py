from datetime import datetime

from pydantic import BaseModel

from app.schemas.content import ContentResponse


class CampaignGenerate(BaseModel):
    brand_id: int
    product_id: int | None = None
    creator_profile_id: int
    platform: str = "instagram"
    language: str = "es"
    custom_prompt: str | None = None


class CampaignResponse(BaseModel):
    id: int
    brand_id: int
    product_id: int | None
    creator_profile_id: int
    platform: str
    language: str
    status: str
    custom_prompt: str | None
    total_credits_used: int
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class CampaignDetailResponse(CampaignResponse):
    contents: list[ContentResponse] = []
