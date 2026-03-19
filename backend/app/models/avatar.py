import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class AvatarStyle(str, enum.Enum):
    CASUAL = "casual"
    PROFESSIONAL = "professional"
    ENERGETIC = "energetic"
    MINIMALIST = "minimalist"


class AvatarGender(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    NON_BINARY = "non_binary"


class Avatar(Base):
    __tablename__ = "avatars"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    style: Mapped[str] = mapped_column(String(20))
    gender: Mapped[str] = mapped_column(String(20))
    age_range: Mapped[str] = mapped_column(String(20))
    description: Mapped[str | None] = mapped_column(Text)
    thumbnail_url: Mapped[str | None] = mapped_column(String(500))
    heygen_avatar_id: Mapped[str | None] = mapped_column(String(255))
    flux_lora_id: Mapped[str | None] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
