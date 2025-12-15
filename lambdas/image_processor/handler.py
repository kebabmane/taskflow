"""Lambda function for processing image attachments and generating thumbnails."""

import os
import urllib.parse
from io import BytesIO

import boto3
from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.metrics import MetricUnit
from aws_lambda_powertools.utilities.typing import LambdaContext
from PIL import Image

THUMBNAIL_SIZE = (200, 200)
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}

logger = Logger()
tracer = Tracer()
metrics = Metrics()

s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")

BUCKET = os.environ["S3_BUCKET"]
TASKS_TABLE = os.environ["DYNAMODB_TASKS_TABLE"]


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics(capture_cold_start_metric=True)
def handler(event: dict, context: LambdaContext) -> dict:
    """Process S3 upload events and generate thumbnails for images."""
    for record in event.get("Records", []):
        try:
            bucket = record["s3"]["bucket"]["name"]
            key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])

            # Check if this is an image file
            ext = os.path.splitext(key)[1].lower()
            if ext not in IMAGE_EXTENSIONS:
                logger.info("Skipping non-image file", extra={"key": key})
                continue

            # Skip if this is already a thumbnail
            if "/thumbnails/" in key:
                logger.info("Skipping thumbnail", extra={"key": key})
                continue

            logger.info("Processing image", extra={"key": key})

            # Download the image
            response = s3.get_object(Bucket=bucket, Key=key)
            image_data = response["Body"].read()

            # Generate thumbnail
            thumbnail_key = generate_thumbnail(bucket, key, image_data)

            # Update DynamoDB with thumbnail key
            update_task_thumbnail(key, thumbnail_key)

            logger.info("Successfully processed image", extra={"key": key, "thumbnail_key": thumbnail_key})
            metrics.add_metric(name="ImagesProcessed", unit=MetricUnit.Count, value=1)

        except Exception as e:
            logger.exception("Error processing record", extra={"error": str(e)})
            metrics.add_metric(name="ProcessingErrors", unit=MetricUnit.Count, value=1)
            raise

    return {"statusCode": 200, "body": "Processing complete"}


@tracer.capture_method
def generate_thumbnail(bucket: str, key: str, image_data: bytes) -> str:
    """Generate a thumbnail and upload to S3."""
    # Parse the key to construct thumbnail path
    # Format: attachments/{user_id}/{task_id}/{attachment_id}.{ext}
    parts = key.rsplit("/", 1)
    if len(parts) != 2:
        raise ValueError(f"Invalid key format: {key}")

    base_path = parts[0]
    filename = parts[1]
    name, ext = os.path.splitext(filename)

    thumbnail_key = f"{base_path}/thumbnails/{name}_thumb.jpg"

    # Create thumbnail
    img = Image.open(BytesIO(image_data))

    # Convert to RGB if necessary (for PNG with transparency)
    if img.mode in ("RGBA", "P"):
        img = img.convert("RGB")

    img.thumbnail(THUMBNAIL_SIZE, Image.Resampling.LANCZOS)

    # Save to buffer
    buffer = BytesIO()
    img.save(buffer, format="JPEG", quality=85)
    buffer.seek(0)

    # Upload thumbnail
    s3.put_object(
        Bucket=bucket,
        Key=thumbnail_key,
        Body=buffer.getvalue(),
        ContentType="image/jpeg",
    )

    return thumbnail_key


@tracer.capture_method
def update_task_thumbnail(s3_key: str, thumbnail_key: str) -> None:
    """Update the task in DynamoDB with the thumbnail key."""
    # Parse user_id, task_id, and attachment_id from the S3 key
    # Format: attachments/{user_id}/{task_id}/{attachment_id}.{ext}
    parts = s3_key.split("/")
    if len(parts) < 4:
        logger.warning("Cannot parse key for DynamoDB update", extra={"s3_key": s3_key})
        return

    user_id = parts[1]
    task_id = parts[2]
    attachment_id = os.path.splitext(parts[3])[0]

    table = dynamodb.Table(TASKS_TABLE)

    # Get the task to find the attachment index
    response = table.get_item(Key={"userId": user_id, "taskId": task_id})
    item = response.get("Item")
    if not item:
        logger.warning("Task not found", extra={"user_id": user_id, "task_id": task_id})
        return

    attachments = item.get("attachments", [])
    for i, att in enumerate(attachments):
        if att.get("attachmentId") == attachment_id:
            # Update the thumbnail key for this attachment
            table.update_item(
                Key={"userId": user_id, "taskId": task_id},
                UpdateExpression=f"SET attachments[{i}].thumbnailKey = :tk",
                ExpressionAttributeValues={":tk": thumbnail_key},
            )
            logger.info("Updated thumbnail for attachment", extra={"attachment_id": attachment_id})
            return

    logger.warning("Attachment not found", extra={"attachment_id": attachment_id})
