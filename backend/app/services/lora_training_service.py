import replicate

from app.core.config import settings

replicate_client = replicate.Client(api_token=settings.REPLICATE_API_TOKEN)


async def start_lora_training(
    training_photos_urls: list[str],
    trigger_word: str,
    training_name: str,
) -> dict:
    """Start a Flux LoRA training job on Replicate.

    Requires 10-20 high-quality photos of the subject from different angles.
    Returns a training object with an ID to poll for status.
    """
    # Create a zip of images or pass URLs directly
    # Replicate's flux-dev-lora-trainer expects a zip file or URL list
    training = replicate_client.trainings.create(
        version="ostris/flux-dev-lora-trainer:d995297071a44dcb72244e6c19462f9670ab0ab0d3c4a4abe770f025d1b4c8c3",
        input={
            "input_images": training_photos_urls[0],  # URL to zip of training images
            "trigger_word": trigger_word,
            "steps": 1000,
            "lora_rank": 16,
            "learning_rate": 0.0004,
            "caption_prefix": f"a photo of {trigger_word}, ",
        },
        destination=f"{settings.REPLICATE_API_TOKEN.split('_')[0]}/{training_name}",
    )
    return {
        "training_id": training.id,
        "status": training.status,
        "model": training.destination,
    }


async def check_lora_training_status(training_id: str) -> dict:
    """Check the status of a LoRA training job."""
    training = replicate_client.trainings.get(training_id)
    result = {
        "training_id": training.id,
        "status": training.status,
    }
    if training.status == "succeeded" and training.output:
        result["model_url"] = training.output.get("version")
    return result
