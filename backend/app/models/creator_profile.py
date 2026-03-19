import enum
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TrainingStatus(str, enum.Enum):
    NOT_STARTED = "not_started"
    UPLOADING = "uploading"
    TRAINING = "training"
    READY = "ready"
    FAILED = "failed"


class CreatorProfile(Base):
    __tablename__ = "creator_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    name: Mapped[str] = mapped_column(String(255))
    physical_description: Mapped[str | None] = mapped_column(Text)

    # HeyGen avatar
    heygen_avatar_id: Mapped[str | None] = mapped_column(String(255))
    avatar_training_status: Mapped[str] = mapped_column(
        String(20), default=TrainingStatus.NOT_STARTED.value
    )
    training_video_url: Mapped[str | None] = mapped_column(String(500))

    # Voice clone
    voice_id: Mapped[str | None] = mapped_column(String(255))
    voice_provider: Mapped[str | None] = mapped_column(String(50))  # heygen / elevenlabs
    voice_training_status: Mapped[str] = mapped_column(
        String(20), default=TrainingStatus.NOT_STARTED.value
    )
    training_audio_url: Mapped[str | None] = mapped_column(String(500))

    # Flux LoRA for image generation
    lora_model_id: Mapped[str | None] = mapped_column(String(255))
    lora_trigger_word: Mapped[str | None] = mapped_column(String(100))
    lora_training_status: Mapped[str] = mapped_column(
        String(20), default=TrainingStatus.NOT_STARTED.value
    )
    training_photos_url: Mapped[str | None] = mapped_column(Text)  # JSON list of URLs

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship("User", back_populates="creator_profiles")
    campaigns = relationship("Campaign", back_populates="creator_profile")
    contents = relationship("Content", back_populates="creator_profile")
