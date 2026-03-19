import json

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.creator_profile import CreatorProfile, TrainingStatus
from app.models.user import User
from app.schemas.creator_profile import (
    CreatorProfileCreate,
    CreatorProfileResponse,
    CreatorProfileUpdate,
)
from app.services import storage_service
from app.services.avatar_training_service import (
    check_avatar_training_status,
    create_instant_avatar,
)
from app.services.lora_training_service import (
    check_lora_training_status,
    start_lora_training,
)
from app.services.voice_clone_service import check_voice_status, create_voice_clone

router = APIRouter(prefix="/creator-profile", tags=["creator-profile"])


@router.get("/", response_model=list[CreatorProfileResponse])
def list_profiles(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.query(CreatorProfile).filter(CreatorProfile.user_id == user.id).all()


@router.post("/", response_model=CreatorProfileResponse, status_code=201)
def create_profile(
    data: CreatorProfileCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = CreatorProfile(user_id=user.id, **data.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/{profile_id}", response_model=CreatorProfileResponse)
def get_profile(
    profile_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _get_user_profile(profile_id, user, db)
    return profile


@router.patch("/{profile_id}", response_model=CreatorProfileResponse)
def update_profile(
    profile_id: int,
    data: CreatorProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _get_user_profile(profile_id, user, db)
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/upload-video", response_model=CreatorProfileResponse)
async def upload_training_video(
    profile_id: int,
    file: UploadFile,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload training video for HeyGen avatar creation."""
    profile = _get_user_profile(profile_id, user, db)
    file_bytes = await file.read()
    url = await storage_service.upload_training_video(file_bytes, file.filename)
    profile.training_video_url = url
    profile.avatar_training_status = TrainingStatus.UPLOADING.value
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/upload-audio", response_model=CreatorProfileResponse)
async def upload_training_audio(
    profile_id: int,
    file: UploadFile,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload training audio for voice cloning."""
    profile = _get_user_profile(profile_id, user, db)
    file_bytes = await file.read()
    url = await storage_service.upload_training_audio(file_bytes, file.filename)
    profile.training_audio_url = url
    profile.voice_training_status = TrainingStatus.UPLOADING.value
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/upload-photos", response_model=CreatorProfileResponse)
async def upload_training_photos(
    profile_id: int,
    files: list[UploadFile],
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload training photos for LoRA training (10-20 photos recommended)."""
    profile = _get_user_profile(profile_id, user, db)
    file_data = [(await f.read(), f.filename) for f in files]
    urls = await storage_service.upload_training_photos(file_data)
    profile.training_photos_url = json.dumps(urls)
    profile.lora_training_status = TrainingStatus.UPLOADING.value
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/train-avatar", response_model=CreatorProfileResponse)
async def train_avatar(
    profile_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start HeyGen avatar training from uploaded video."""
    profile = _get_user_profile(profile_id, user, db)
    if not profile.training_video_url:
        raise HTTPException(status_code=400, detail="Upload training video first")

    result = await create_instant_avatar(
        training_video_url=profile.training_video_url,
        avatar_name=profile.name,
    )
    avatar_id = result.get("data", {}).get("avatar_id")
    if avatar_id:
        profile.heygen_avatar_id = avatar_id
    profile.avatar_training_status = TrainingStatus.TRAINING.value
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/train-voice", response_model=CreatorProfileResponse)
async def train_voice(
    profile_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start voice cloning from uploaded audio."""
    profile = _get_user_profile(profile_id, user, db)
    if not profile.training_audio_url:
        raise HTTPException(status_code=400, detail="Upload training audio first")

    result = await create_voice_clone(
        audio_url=profile.training_audio_url,
        voice_name=f"{profile.name}_voice",
    )
    voice_id = result.get("data", {}).get("voice_id")
    if voice_id:
        profile.voice_id = voice_id
        profile.voice_provider = "heygen"
    profile.voice_training_status = TrainingStatus.TRAINING.value
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/{profile_id}/train-lora", response_model=CreatorProfileResponse)
async def train_lora(
    profile_id: int,
    trigger_word: str = "CRTR",
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Start LoRA training from uploaded photos."""
    profile = _get_user_profile(profile_id, user, db)
    if not profile.training_photos_url:
        raise HTTPException(status_code=400, detail="Upload training photos first")

    photo_urls = json.loads(profile.training_photos_url)
    result = await start_lora_training(
        training_photos_urls=photo_urls,
        trigger_word=trigger_word,
        training_name=f"creator-{profile.id}",
    )
    if result.get("model"):
        profile.lora_model_id = result["model"]
    profile.lora_trigger_word = trigger_word
    profile.lora_training_status = TrainingStatus.TRAINING.value
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/{profile_id}/training-status")
async def get_training_status(
    profile_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Poll all training statuses and update if completed."""
    profile = _get_user_profile(profile_id, user, db)
    updated = False

    # Check avatar training
    if profile.avatar_training_status == TrainingStatus.TRAINING.value and profile.heygen_avatar_id:
        try:
            result = await check_avatar_training_status(profile.heygen_avatar_id)
            status = result.get("data", {}).get("status")
            if status == "completed":
                profile.avatar_training_status = TrainingStatus.READY.value
                updated = True
            elif status == "failed":
                profile.avatar_training_status = TrainingStatus.FAILED.value
                updated = True
        except Exception:
            pass

    # Check voice training
    if profile.voice_training_status == TrainingStatus.TRAINING.value and profile.voice_id:
        try:
            result = await check_voice_status(profile.voice_id)
            status = result.get("data", {}).get("status")
            if status == "completed":
                profile.voice_training_status = TrainingStatus.READY.value
                updated = True
            elif status == "failed":
                profile.voice_training_status = TrainingStatus.FAILED.value
                updated = True
        except Exception:
            pass

    # Check LoRA training
    if profile.lora_training_status == TrainingStatus.TRAINING.value and profile.lora_model_id:
        try:
            result = await check_lora_training_status(profile.lora_model_id)
            if result["status"] == "succeeded":
                profile.lora_training_status = TrainingStatus.READY.value
                if result.get("model_url"):
                    profile.lora_model_id = result["model_url"]
                updated = True
            elif result["status"] == "failed":
                profile.lora_training_status = TrainingStatus.FAILED.value
                updated = True
        except Exception:
            pass

    if updated:
        db.commit()
        db.refresh(profile)

    return {
        "avatar": profile.avatar_training_status,
        "voice": profile.voice_training_status,
        "lora": profile.lora_training_status,
        "is_ready": all([
            profile.avatar_training_status == TrainingStatus.READY.value,
            profile.voice_training_status == TrainingStatus.READY.value,
        ]),
    }


def _get_user_profile(profile_id: int, user: User, db: Session) -> CreatorProfile:
    profile = db.query(CreatorProfile).filter(
        CreatorProfile.id == profile_id,
        CreatorProfile.user_id == user.id,
    ).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Creator profile not found")
    return profile
