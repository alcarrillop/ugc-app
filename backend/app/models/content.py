import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ContentType(str, enum.Enum):
    COPY = "copy"
    IMAGE = "image"
    VIDEO = "video"
    SCRIPT = "script"


class ContentStatus(str, enum.Enum):
    PENDING = "pending"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class ContentPlatform(str, enum.Enum):
    INSTAGRAM = "instagram"
    TIKTOK = "tiktok"
    YOUTUBE_SHORTS = "youtube_shorts"
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    GENERAL = "general"


class Content(Base):
    __tablename__ = "contents"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"))
    creator_profile_id: Mapped[int | None] = mapped_column(ForeignKey("creator_profiles.id"))
    product_id: Mapped[int | None] = mapped_column(ForeignKey("products.id"))
    campaign_id: Mapped[int | None] = mapped_column(ForeignKey("campaigns.id"))

    content_type: Mapped[str] = mapped_column(String(20))
    platform: Mapped[str] = mapped_column(String(20), default=ContentPlatform.GENERAL.value)
    status: Mapped[str] = mapped_column(String(20), default=ContentStatus.PENDING.value)

    prompt: Mapped[str | None] = mapped_column(Text)
    generated_text: Mapped[str | None] = mapped_column(Text)
    asset_url: Mapped[str | None] = mapped_column(String(500))
    thumbnail_url: Mapped[str | None] = mapped_column(String(500))

    credits_used: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    brand = relationship("Brand", back_populates="contents")
    creator_profile = relationship("CreatorProfile", back_populates="contents")
    product = relationship("Product")
    campaign = relationship("Campaign", back_populates="contents")
