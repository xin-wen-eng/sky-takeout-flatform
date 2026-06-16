import uuid
from typing import Tuple

import boto3
from botocore.exceptions import ClientError
from fastapi import UploadFile

from app.core.config import settings

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def _s3_client():
    return boto3.client(
        "s3",
        region_name=settings.AWS_REGION,
        aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
        aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    )


def _public_url(key: str) -> str:
    return f"https://{settings.AWS_S3_BUCKET_NAME}.s3.{settings.AWS_REGION}.amazonaws.com/{key}"


async def upload_image(file: UploadFile) -> Tuple[str, str]:
    """
    Upload an image to S3.

    Returns (object_key, public_url).
    Raises ValueError on validation failure, RuntimeError on S3 error.
    """
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise ValueError(
            f"Unsupported file type '{file.content_type}'. "
            f"Allowed: {', '.join(ALLOWED_CONTENT_TYPES)}"
        )

    data = await file.read()
    if len(data) > MAX_FILE_SIZE:
        raise ValueError(f"File too large ({len(data)} bytes). Max is {MAX_FILE_SIZE} bytes.")

    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in (file.filename or "") else "jpg"
    key = f"dishes/{uuid.uuid4().hex}.{ext}"

    try:
        _s3_client().put_object(
            Bucket=settings.AWS_S3_BUCKET_NAME,
            Key=key,
            Body=data,
            ContentType=file.content_type,
        )
    except ClientError as e:
        raise RuntimeError(f"S3 upload failed: {e.response['Error']['Message']}")

    return key, _public_url(key)


def delete_image(key: str) -> None:
    """Delete an object from S3 by key. Silently ignores missing objects."""
    try:
        _s3_client().delete_object(Bucket=settings.AWS_S3_BUCKET_NAME, Key=key)
    except ClientError:
        pass
