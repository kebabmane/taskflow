# TaskFlow

A simple task management application that allows users to create, organize, and track their tasks with file attachments.

## Features

- Create, update, and delete tasks
- Mark tasks as complete
- Set priorities (low, medium, high) and due dates
- Attach files to tasks with automatic thumbnail generation
- User authentication via AWS Cognito
- Daily task reminders via email

## Architecture

TaskFlow is built on AWS with the following components:

- **Frontend**: React + TypeScript + Vite, served via CloudFront
- **Backend**: Python FastAPI running on ECS Fargate
- **Database**: DynamoDB for tasks and user preferences
- **Storage**: S3 for file attachments
- **Authentication**: AWS Cognito
- **Infrastructure**: AWS CDK (Python)

```
Client (React) → CloudFront → ALB → ECS Fargate (FastAPI) → DynamoDB / S3
                                                          → Lambda (image processing, notifications, cleanup)
```

## Project Structure

```
taskflow/
├── backend/          # FastAPI backend service
├── frontend/         # React frontend application
├── infra/            # AWS CDK infrastructure code
├── lambdas/          # Lambda functions
│   ├── image_processor/      # Thumbnail generation for attachments
│   ├── notification_service/ # Daily task reminders
│   └── data_cleanup/         # Clean up old completed tasks
└── docs/             # Documentation
```

## Getting Started

### Prerequisites

- Python 3.12+
- Node.js 18+
- AWS CLI configured with appropriate credentials
- AWS CDK CLI (`npm install -g aws-cdk`)

### Backend Setup

```bash
cd backend
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"

# Copy and configure environment variables
cp .env.example .env

# Run development server
uvicorn taskflow.main:app --reload
```

### Frontend Setup

```bash
cd frontend
npm install

# Copy and configure environment variables
cp .env.example .env

# Run development server
npm run dev
```

### Infrastructure Deployment

```bash
cd infra
uv venv
source .venv/bin/activate
uv pip install -e .

# Deploy to AWS
cdk deploy
```

## Environment Variables

### Backend

| Variable | Description |
|----------|-------------|
| `AWS_REGION` | AWS region (default: us-east-1) |
| `COGNITO_USER_POOL_ID` | Cognito user pool ID |
| `COGNITO_CLIENT_ID` | Cognito app client ID |
| `DYNAMODB_TASKS_TABLE` | DynamoDB table for tasks |
| `DYNAMODB_PREFERENCES_TABLE` | DynamoDB table for user preferences |
| `S3_ATTACHMENTS_BUCKET` | S3 bucket for file attachments |

### Frontend

| Variable | Description |
|----------|-------------|
| `VITE_API_URL` | Backend API URL |
| `VITE_COGNITO_USER_POOL_ID` | Cognito user pool ID |
| `VITE_COGNITO_CLIENT_ID` | Cognito app client ID |
| `VITE_COGNITO_REGION` | AWS region for Cognito |

## API Endpoints

### Tasks
- `GET /api/v1/tasks` - List all tasks
- `POST /api/v1/tasks` - Create a new task
- `GET /api/v1/tasks/{taskId}` - Get task details
- `PUT /api/v1/tasks/{taskId}` - Update a task
- `DELETE /api/v1/tasks/{taskId}` - Delete a task
- `PATCH /api/v1/tasks/{taskId}/status` - Update task status

### Attachments
- `POST /api/v1/tasks/{taskId}/attachments/upload-url` - Get presigned upload URL
- `POST /api/v1/tasks/{taskId}/attachments/confirm` - Confirm upload
- `DELETE /api/v1/tasks/{taskId}/attachments/{attachmentId}` - Delete attachment

### User
- `GET /api/v1/user/profile` - Get user profile
- `PUT /api/v1/user/profile` - Update user profile
- `GET /api/v1/user/preferences` - Get user preferences
- `PUT /api/v1/user/preferences` - Update user preferences

## Testing

### Backend
```bash
cd backend
pytest
```

### Frontend
```bash
cd frontend
npm test
```

## License

MIT
