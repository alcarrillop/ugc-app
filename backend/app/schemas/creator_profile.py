from datetime import datetime

from pydantic import BaseModel


class CreatorProfileCreate(BaseModel):
    name: str
    physical_description: str | None = None


class CreatorProfileUpdate(BaseModel):
    name: str | None = None
    physical_description: str | None = None


class CreatorProfileResponse(BaseModel):
    id: int
    user_id: int
    name: str
    physical_description: str | None

    heygen_avatar_id: str | None
    avatar_training_status: str
    training_video_url: str | None

    voice_id: str | None
    voice_provider: str | None
    voice_training_status: str
    training_audio_url: str | None

    lora_model_id: str | None
    lora_trigger_word: str | None
    lora_training_status: str
    training_photos_url: str | None

    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
