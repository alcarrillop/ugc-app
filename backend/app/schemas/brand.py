from pydantic import BaseModel


class BrandCreate(BaseModel):
    name: str
    description: str | None = None
    website: str | None = None
    tone: str | None = None
    target_audience: str | None = None
    brand_guidelines: str | None = None


class BrandUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    website: str | None = None
    tone: str | None = None
    target_audience: str | None = None
    brand_guidelines: str | None = None


class BrandResponse(BaseModel):
    id: int
    name: str
    description: str | None
    website: str | None
    tone: str | None
    target_audience: str | None
    logo_url: str | None

    model_config = {"from_attributes": True}
