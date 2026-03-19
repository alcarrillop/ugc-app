import uuid
from io import BytesIO

import boto3
from botocore.exceptions import ClientError

from app.core.config import settings

s3_client = boto3.client(
    "s3",
    region_name=settings.S3_REGION,
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
)

BUCKET = settings.S3_BUCKET_NAME


def _generate_key(folder: str, filename: str) -> str:
    ext = filename.rsplit(".", 1)[-1] if "." in filename else "bin"
    return f"{folder}/{uuid.uuid4().hex}.{ext}"


async def upload_file(
    file_bytes: bytes,
    filename: str,
    folder: str,
    content_type: str = "application/octet-stream",
) -> str:
    """Upload a file to S3 and return the public URL."""
    key = _generate_key(folder, filename)
    s3_client.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=BytesIO(file_bytes),
        ContentType=content_type,
    )
    return f"https://{BUCKET}.s3.{settings.S3_REGION}.amazonaws.com/{key}"


async def upload_training_video(file_bytes: bytes, filename: str) -> str:
    return await upload_file(file_bytes, filename, "training/video", "video/mp4")


async def upload_training_audio(file_bytes: bytes, filename: str) -> str:
    return await upload_file(file_bytes, filename, "training/audio", "audio/mpeg")


async def upload_training_photos(files: list[tuple[bytes, str]]) -> list[str]:
    urls = []
    for file_bytes, filename in files:
        url = await upload_file(file_bytes, filename, "training/photos", "image/jpeg")
        urls.append(url)
    return urls


async def upload_product_image(file_bytes: bytes, filename: str) -> str:
    return await upload_file(file_bytes, filename, "products", "image/webp")


async def delete_file(url: str) -> bool:
    """Delete a file from S3 by its URL."""
    try:
        key = url.split(f"{BUCKET}.s3.{settings.S3_REGION}.amazonaws.com/")[1]
        s3_client.delete_object(Bucket=BUCKET, Key=key)
        return True
    except (ClientError, IndexError):
        return False
