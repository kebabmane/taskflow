"""Lambda function for sending daily task reminder notifications."""

import json
import os
from datetime import datetime, timedelta

import boto3
from boto3.dynamodb.conditions import Attr, Key

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")

TASKS_TABLE = os.environ["DYNAMODB_TASKS_TABLE"]
PREFERENCES_TABLE = os.environ["DYNAMODB_PREFERENCES_TABLE"]
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]


def handler(event: dict, context) -> dict:
    """Send daily notifications for tasks due today or overdue."""
    print("Starting daily notification job")

    tasks_table = dynamodb.Table(TASKS_TABLE)
    prefs_table = dynamodb.Table(PREFERENCES_TABLE)

    today = datetime.utcnow().date()
    today_str = today.isoformat()

    # Get all users with notifications enabled
    users_with_notifications = get_users_with_notifications(prefs_table)
    print(f"Found {len(users_with_notifications)} users with notifications enabled")

    notification_count = 0

    for user_id in users_with_notifications:
        # Get tasks due today or overdue for this user
        tasks = get_tasks_due(tasks_table, user_id, today_str)

        if tasks:
            send_notification(user_id, tasks)
            notification_count += 1

    print(f"Sent {notification_count} notifications")

    return {
        "statusCode": 200,
        "body": json.dumps({"notificationsSent": notification_count}),
    }


def get_users_with_notifications(prefs_table) -> list[str]:
    """Get all user IDs that have notifications enabled."""
    users = []

    # Scan the preferences table for users with notifications enabled
    response = prefs_table.scan(
        FilterExpression=Attr("notificationEnabled").eq(True),
        ProjectionExpression="userId",
    )

    for item in response.get("Items", []):
        users.append(item["userId"])

    # Handle pagination
    while "LastEvaluatedKey" in response:
        response = prefs_table.scan(
            FilterExpression=Attr("notificationEnabled").eq(True),
            ProjectionExpression="userId",
            ExclusiveStartKey=response["LastEvaluatedKey"],
        )
        for item in response.get("Items", []):
            users.append(item["userId"])

    return users


def get_tasks_due(tasks_table, user_id: str, today_str: str) -> list[dict]:
    """Get tasks that are due today or overdue for a user."""
    response = tasks_table.query(
        KeyConditionExpression=Key("userId").eq(user_id),
        FilterExpression=Attr("status").ne("completed")
        & Attr("dueDate").exists()
        & Attr("dueDate").lte(today_str + "T23:59:59Z"),
    )

    return response.get("Items", [])


def send_notification(user_id: str, tasks: list[dict]) -> None:
    """Send notification to user about their due tasks."""
    task_count = len(tasks)
    overdue_count = sum(
        1
        for t in tasks
        if t.get("dueDate", "").split("T")[0] < datetime.utcnow().date().isoformat()
    )

    subject = f"TaskFlow: You have {task_count} task{'s' if task_count > 1 else ''} due"

    message_lines = [
        f"Hi there!",
        f"",
        f"You have {task_count} task{'s' if task_count > 1 else ''} that need your attention:",
        f"",
    ]

    for task in tasks[:10]:  # Limit to first 10 tasks
        due_date = task.get("dueDate", "").split("T")[0]
        priority = task.get("priority", "medium").upper()
        status = "OVERDUE" if due_date < datetime.utcnow().date().isoformat() else "DUE TODAY"
        message_lines.append(f"  - [{status}] {task['title']} (Priority: {priority})")

    if len(tasks) > 10:
        message_lines.append(f"  ... and {len(tasks) - 10} more tasks")

    message_lines.extend(
        [
            f"",
            f"Log in to TaskFlow to manage your tasks.",
            f"",
            f"Best,",
            f"The TaskFlow Team",
        ]
    )

    message = "\n".join(message_lines)

    # Publish to SNS topic
    # In production, you'd filter by user subscription or use SES directly
    sns.publish(
        TopicArn=SNS_TOPIC_ARN,
        Subject=subject,
        Message=message,
        MessageAttributes={
            "userId": {"DataType": "String", "StringValue": user_id},
        },
    )

    print(f"Sent notification to user {user_id} for {task_count} tasks")
