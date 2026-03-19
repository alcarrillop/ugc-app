import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CampaignStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    PARTIAL = "partial"  # some content failed
    FAILED = "failed"


class Campaign(Base):
    __tablename__ = "campaigns"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"))
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    creator_profile_id: Mapped[int] = mapped_column(ForeignKey("creator_profiles.id"))

    platform: Mapped[str] = mapped_column(String(20), default="instagram")
    language: Mapped[str] = mapped_column(String(10), default="es")
    status: Mapped[str] = mapped_column(String(20), default=CampaignStatus.PENDING.value)
    custom_prompt: Mapped[str | None] = mapped_column(Text)

    total_credits_used: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    brand = relationship("Brand", back_populates="campaigns")
    product = relationship("Product")
    creator_profile = relationship("CreatorProfile", back_populates="campaigns")
    contents = relationship("Content", back_populates="campaign", cascade="all, delete-orphan")
