# TaskFlow Backend

FastAPI backend for the TaskFlow task management application.

## Setup

```bash
# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Run development server
uvicorn taskflow.main:app --reload
```

## Environment Variables

- `AWS_REGION` - AWS region (default: us-east-1)
- `COGNITO_USER_POOL_ID` - Cognito user pool ID
- `COGNITO_CLIENT_ID` - Cognito app client ID
- `DYNAMODB_TASKS_TABLE` - DynamoDB table for tasks
- `DYNAMODB_PREFERENCES_TABLE` - DynamoDB table for user preferences
- `S3_ATTACHMENTS_BUCKET` - S3 bucket for file attachments

## Testing

```bash
pytest
```
