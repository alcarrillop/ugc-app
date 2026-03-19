from pydantic import BaseModel


class ProductCreate(BaseModel):
    name: str
    description: str | None = None
    category: str | None = None
    key_features: str | None = None


class ProductResponse(BaseModel):
    id: int
    brand_id: int
    name: str
    description: str | None
    category: str | None
    key_features: str | None
    image_urls: list[str] | None

    model_config = {"from_attributes": True}
