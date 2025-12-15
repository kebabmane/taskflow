"""Lambda function for cleaning up old completed tasks."""

import os
from datetime import datetime, timedelta

import boto3
from aws_lambda_powertools import Logger, Metrics, Tracer
from aws_lambda_powertools.metrics import MetricUnit
from aws_lambda_powertools.utilities.typing import LambdaContext
from boto3.dynamodb.conditions import Attr

logger = Logger()
tracer = Tracer()
metrics = Metrics()

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")

TASKS_TABLE = os.environ["DYNAMODB_TASKS_TABLE"]
S3_BUCKET = os.environ["S3_BUCKET"]
RETENTION_DAYS = 90


@logger.inject_lambda_context
@tracer.capture_lambda_handler
@metrics.log_metrics(capture_cold_start_metric=True)
def handler(event: dict, context: LambdaContext) -> dict:
    """Clean up completed tasks older than RETENTION_DAYS."""
    logger.info(f"Starting cleanup job for tasks completed more than {RETENTION_DAYS} days ago")

    tasks_table = dynamodb.Table(TASKS_TABLE)

    cutoff_date = datetime.utcnow() - timedelta(days=RETENTION_DAYS)
    cutoff_str = cutoff_date.isoformat()

    deleted_tasks = 0
    deleted_files = 0

    # Scan for completed tasks older than cutoff
    response = tasks_table.scan(
        FilterExpression=Attr("status").eq("completed")
        & Attr("completedAt").exists()
        & Attr("completedAt").lt(cutoff_str),
    )

    tasks_to_delete = response.get("Items", [])

    # Handle pagination
    while "LastEvaluatedKey" in response:
        response = tasks_table.scan(
            FilterExpression=Attr("status").eq("completed")
            & Attr("completedAt").exists()
            & Attr("completedAt").lt(cutoff_str),
            ExclusiveStartKey=response["LastEvaluatedKey"],
        )
        tasks_to_delete.extend(response.get("Items", []))

    logger.info("Found tasks to delete", extra={"count": len(tasks_to_delete)})

    for task in tasks_to_delete:
        user_id = task["userId"]
        task_id = task["taskId"]

        # Delete attachments from S3
        attachments = task.get("attachments", [])
        if attachments:
            files_deleted = delete_attachments(attachments)
            deleted_files += files_deleted

        # Delete the task from DynamoDB
        tasks_table.delete_item(Key={"userId": user_id, "taskId": task_id})
        deleted_tasks += 1

        logger.debug("Deleted task", extra={"task_id": task_id, "user_id": user_id})

    logger.info("Cleanup complete", extra={"deleted_tasks": deleted_tasks, "deleted_files": deleted_files})
    metrics.add_metric(name="TasksDeleted", unit=MetricUnit.Count, value=deleted_tasks)
    metrics.add_metric(name="FilesDeleted", unit=MetricUnit.Count, value=deleted_files)

    return {
        "statusCode": 200,
        "body": {
            "deletedTasks": deleted_tasks,
            "deletedFiles": deleted_files,
        },
    }


@tracer.capture_method
def delete_attachments(attachments: list[dict]) -> int:
    """Delete attachment files from S3."""
    objects_to_delete = []

    for att in attachments:
        s3_key = att.get("s3Key")
        if s3_key:
            objects_to_delete.append({"Key": s3_key})

        thumbnail_key = att.get("thumbnailKey")
        if thumbnail_key:
            objects_to_delete.append({"Key": thumbnail_key})

    if not objects_to_delete:
        return 0

    # Delete in batches of 1000 (S3 limit)
    total_deleted = 0
    for i in range(0, len(objects_to_delete), 1000):
        batch = objects_to_delete[i : i + 1000]
        try:
            s3.delete_objects(Bucket=S3_BUCKET, Delete={"Objects": batch})
            total_deleted += len(batch)
        except Exception as e:
            logger.exception("Error deleting S3 objects", extra={"error": str(e)})

    return total_deleted
