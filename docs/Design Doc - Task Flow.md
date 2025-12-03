# TaskFlow - Simple Task Management App
## Architecture Design Document

**Document Version:** 1.0  
**Date:** 2025-12-04  
**Author:** Engineering Team  
**Status:** Under Review

---

## 1. Executive Summary

TaskFlow is a simple task management application that allows users to create, organize, and track their tasks. Users can create tasks, mark them complete, and attach files.

**Target Markets:** Global  
**Compliance Requirements:** SOC 2  
**Expected Scale:** 100K users in year 1

---

## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Layer                              │
│                    [Web App (React)]                             │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                     CDN Layer                                    │
│                   [CloudFront]                                   │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API Layer                                   │
│              [Application Load Balancer]                         │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                    Application Layer                             │
│         [ECS Fargate - Python FastAPI Container]                │
│  - Task CRUD operations                                          │
│  - User management                                               │
│  - File upload coordination                                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┬──────────────┐
         ▼               ▼               ▼              ▼
┌─────────────┐  ┌─────────────┐  ┌──────────┐  ┌─────────────┐
│  DynamoDB   │  │     S3      │  │ Lambda   │  │  Lambda     │
│   (Tasks)   │  │   (Files)   │  │ (Image   │  │(Notification│
│             │  │             │  │ Process) │  │  Service)   │
└─────────────┘  └─────────────┘  └──────────┘  └─────────────┘
                                         │              │
                                         ▼              ▼
                                   ┌──────────┐  ┌─────────────┐
                                   │ Lambda   │  │    SNS      │
                                   │ (Data    │  │             │
                                   │ Cleanup) │  └─────────────┘
                                   └──────────┘
```

### 2.2 AWS Services

**Compute & Application:**
- Amazon ECS Fargate (Python FastAPI container)
- AWS Lambda (Python 3.12 for image processing, notifications, cleanup)
- Application Load Balancer

**Data Storage:**
- Amazon DynamoDB (tasks, user preferences)
- Amazon S3 (file attachments)

**Authentication & Security:**
- Amazon Cognito User Pools
- AWS Secrets Manager
- AWS KMS

**Content Delivery:**
- Amazon CloudFront

**Monitoring:**
- Amazon CloudWatch
- AWS X-Ray

---

## 3. AWS Account Structure

### 3.1 Multi-Account Strategy

```
taskflow-org (AWS Organization)
│
├── taskflow-management (Management Account)
│   └── AWS Organizations, Billing
│
├── taskflow-security (Security Account)
│   └── AWS Security Hub, GuardDuty, CloudTrail
│
├── taskflow-dev (Development)
│   ├── VPC: 10.0.0.0/16
│   └── All services (dev environment)
│
├── taskflow-staging (Staging)
│   ├── VPC: 10.1.0.0/16
│   └── All services (staging environment)
│
└── taskflow-prod (Production)
    ├── VPC: 10.10.0.0/16
    ├── Region: us-east-1 (primary)
    └── All services
```

### 3.2 Network Architecture

**VPC Design (per environment):**
- Public Subnets (2 AZs): ALB
- Private Subnets (2 AZs): ECS Fargate tasks
- CIDR: /16 per VPC, /24 per subnet

**Connectivity:**
- VPC Endpoints for S3, DynamoDB
- NAT Gateway for outbound internet access

---

## 4. Data Model

### 4.1 DynamoDB Tables

**tasks-table**
```
Partition Key: userId (String)
Sort Key: taskId (String)
GSI-1: status-dueDate-index

Attributes:
- taskId: UUID
- userId: String
- title: String (max 200 chars)
- description: String (max 2000 chars)
- status: String (todo, in_progress, completed)
- priority: String (low, medium, high)
- dueDate: ISO8601 timestamp (optional)
- attachments: List<String> (S3 keys)
- createdAt: ISO8601 timestamp
- updatedAt: ISO8601 timestamp
- completedAt: ISO8601 timestamp (optional)
```

**user-preferences-table**
```
Partition Key: userId (String)

Attributes:
- userId: String
- email: String
- displayName: String
- notificationEnabled: Boolean
- theme: String (light, dark)
- createdAt: ISO8601 timestamp
- updatedAt: ISO8601 timestamp
```

### 4.2 S3 Bucket Structure

**taskflow-attachments-{region}-{account-id}**
```
/attachments/{user-id}/{task-id}/{file-id}.{ext}
/attachments/{user-id}/{task-id}/thumbnails/{file-id}_thumb.jpg
```

**taskflow-webapp-{region}-{account-id}**
```
/static/
/index.html
```

---

## 5. API Design

### 5.1 REST API Endpoints

**Authentication**
```
POST   /api/v1/auth/login
POST   /api/v1/auth/logout
POST   /api/v1/auth/refresh
```

**Tasks**
```
GET    /api/v1/tasks
POST   /api/v1/tasks
GET    /api/v1/tasks/{taskId}
PUT    /api/v1/tasks/{taskId}
DELETE /api/v1/tasks/{taskId}
PATCH  /api/v1/tasks/{taskId}/status
```

**File Attachments**
```
POST   /api/v1/tasks/{taskId}/attachments/upload-url
POST   /api/v1/tasks/{taskId}/attachments/confirm
DELETE /api/v1/tasks/{taskId}/attachments/{attachmentId}
```

**User**
```
GET    /api/v1/user/profile
PUT    /api/v1/user/profile
GET    /api/v1/user/preferences
PUT    /api/v1/user/preferences
```

### 5.2 API Request/Response Examples

**POST /api/v1/tasks**
```json
Request:
{
  "title": "Complete project proposal",
  "description": "Write and submit Q1 project proposal",
  "priority": "high",
  "dueDate": "2025-12-15T17:00:00Z"
}

Response:
{
  "taskId": "550e8400-e29b-41d4-a716-446655440000",
  "userId": "770e8400-e29b-41d4-a716-446655440002",
  "title": "Complete project proposal",
  "description": "Write and submit Q1 project proposal",
  "status": "todo",
  "priority": "high",
  "dueDate": "2025-12-15T17:00:00Z",
  "attachments": [],
  "createdAt": "2025-12-04T08:30:00Z",
  "updatedAt": "2025-12-04T08:30:00Z"
}
```

**GET /api/v1/tasks**
```json
Response:
{
  "tasks": [
    {
      "taskId": "550e8400-e29b-41d4-a716-446655440000",
      "title": "Complete project proposal",
      "status": "in_progress",
      "priority": "high",
      "dueDate": "2025-12-15T17:00:00Z",
      "createdAt": "2025-12-04T08:30:00Z"
    }
  ],
  "count": 1
}
```

---

## 6. Authentication & Authorization

### 6.1 Cognito User Pool Configuration

**User Attributes:**
- email (required, verified)
- name
- preferred_username

**Password Policy:**
- Minimum length: 12 characters
- Require uppercase, lowercase, numbers, special characters

**MFA Configuration:**
- Optional MFA (TOTP)
- Users can enable MFA in settings

### 6.2 API Authorization

**JWT Token Structure:**
```json
{
  "sub": "770e8400-e29b-41d4-a716-446655440002",
  "cognito:username": "john_doe",
  "email": "john@example.com",
  "iat": 1701177600,
  "exp": 1701264000
}
```

**Authorization:**
- All API endpoints require authentication
- Users can only access their own tasks

---

## 7. Lambda Functions

### 7.1 Image Processing Lambda

**Trigger:** S3 event on file upload  
**Runtime:** Python 3.12  
**Purpose:** Generate thumbnails for image attachments

```
S3 upload event
    ↓
Lambda triggered
    ↓
├─→ Download image from S3
├─→ Generate thumbnail (200x200)
├─→ Upload thumbnail to S3
└─→ Update task metadata in DynamoDB
```

### 7.2 Notification Lambda

**Trigger:** EventBridge scheduled rule (daily)  
**Runtime:** Python 3.12  
**Purpose:** Send daily task reminders

```
EventBridge trigger (9am daily)
    ↓
Lambda execution
    ↓
├─→ Query DynamoDB for tasks due today
├─→ Filter users with notifications enabled
├─→ Send email via SNS
└─→ Log notification sent
```

### 7.3 Data Cleanup Lambda

**Trigger:** EventBridge scheduled rule (weekly)  
**Runtime:** Python 3.12  
**Purpose:** Clean up old completed tasks

```
EventBridge trigger (Sunday 2am)
    ↓
Lambda execution
    ↓
├─→ Query completed tasks > 90 days old
├─→ Delete associated S3 files
├─→ Delete DynamoDB records
└─→ Log cleanup metrics
```

---

## 8. ECS Fargate Configuration

### 8.1 Container Specifications

**Image:** Python 3.12 with FastAPI  
**CPU:** 0.5 vCPU  
**Memory:** 1 GB  
**Desired Count:** 2 (production), 1 (dev/staging)

**Environment Variables:**
- AWS_REGION
- DYNAMODB_TASKS_TABLE
- DYNAMODB_PREFERENCES_TABLE
- S3_ATTACHMENTS_BUCKET
- COGNITO_USER_POOL_ID
- COGNITO_CLIENT_ID

**Health Check:**
- Path: /health
- Interval: 30 seconds
- Timeout: 5 seconds
- Healthy threshold: 2
- Unhealthy threshold: 3

### 8.2 Auto Scaling

**Target Tracking:**
- Metric: CPU utilization
- Target: 70%
- Min tasks: 2
- Max tasks: 10

---

## 9. Monitoring & Observability

### 9.1 CloudWatch Metrics

**Application Metrics:**
- API request count (per endpoint)
- API latency (p50, p95, p99)
- Error rates (4xx, 5xx)
- ECS task count
- Lambda invocation count

### 9.2 CloudWatch Alarms

**Critical Alarms:**
- ALB 5xx errors > 1% for 5 minutes
- ECS task count < 1 for 2 minutes
- Lambda error rate > 5% for 5 minutes

**Warning Alarms:**
- API latency p99 > 2 seconds for 10 minutes
- DynamoDB throttled requests > 10 for 5 minutes

### 9.3 Logging

**Log Groups:**
- /ecs/taskflow-api
- /aws/lambda/image-processor
- /aws/lambda/notification-service
- /aws/lambda/data-cleanup

**Log Retention:**
- Development: 7 days
- Staging: 30 days
- Production: 90 days

---

## 10. Disaster Recovery & Backup

### 10.1 RTO/RPO Targets

| Service | RTO | RPO |
|---------|-----|-----|
| ALB | 15 minutes | 0 (stateless) |
| ECS Fargate | 15 minutes | 0 (stateless) |
| DynamoDB | 30 minutes | 5 minutes |
| S3 | 30 minutes | 0 (replicated) |

### 10.2 Backup Strategy

**DynamoDB:**
- Point-in-time recovery enabled
- Daily backups retained for 35 days

**S3:**
- Versioning enabled
- Lifecycle policy: delete versions after 30 days

---

## 11. Security Architecture

### 11.1 Network Security

**VPC Configuration:**
- Private subnets for ECS tasks
- Public subnets only for ALB
- Security groups with least privilege

**Security Group Rules:**
```
ALB Security Group:
- Inbound: 443 from 0.0.0.0/0 (HTTPS)
- Outbound: 8000 to ECS security group

ECS Security Group:
- Inbound: 8000 from ALB security group only
- Outbound: 443 to 0.0.0.0/0 (HTTPS)
```

### 11.2 Data Protection

**Encryption at Rest:**
- DynamoDB: AWS managed keys
- S3: Server-side encryption (SSE-S3)

**Encryption in Transit:**
- All API endpoints require HTTPS (TLS 1.2+)
- CloudFront requires HTTPS

### 11.3 Secrets Management

**AWS Secrets Manager:**
- Cognito client secret
- JWT signing keys

**Rotation Policy:**
- JWT signing keys: 180 days

---

## 12. Compliance & Data Privacy

### 12.1 Data Retention

**User Data:**
- Active accounts: retained indefinitely
- Deleted accounts: 30-day grace period, then permanent deletion

**Task Data:**
- Active tasks: retained indefinitely
- Completed tasks: retained for 90 days, then deleted
- Deleted tasks: permanent deletion

**Logs:**
- Application logs: 90 days

---

## 13. Deployment Strategy

### 13.1 CI/CD Pipeline

```
GitHub Repository
    ↓
GitHub Actions (CI)
    ├─→ Run unit tests
    ├─→ Build Docker image
    ├─→ Push to ECR
    └─→ Security scanning
    ↓
AWS CodePipeline (CD)
    ├─→ Deploy to Dev (auto)
    ├─→ Run smoke tests
    ├─→ Deploy to Staging (auto)
    ├─→ Run integration tests
    └─→ Deploy to Prod (manual approval)
```

### 13.2 Infrastructure as Code

**AWS CDK (Python):**
- VPC and networking
- ECS cluster and service
- Lambda functions
- DynamoDB tables
- S3 buckets
- CloudFront distribution

### 13.3 ECS Deployment

**Rolling Update:**
- Minimum healthy percent: 100%
- Maximum percent: 200%
- New task starts before old task stops

---

## 14. Cost Optimization

### 14.1 Estimated Monthly Costs (Production)

| Service | Estimated Cost |
|---------|----------------|
| ECS Fargate | $50 |
| ALB | $25 |
| DynamoDB | $10 |
| S3 | $5 |
| CloudFront | $10 |
| Lambda | $5 |
| Data Transfer | $10 |
| **Total** | **$115/month** |

### 14.2 Cost Optimization Strategies

- ECS: Right-size CPU/memory based on usage
- DynamoDB: Use on-demand pricing
- S3: Lifecycle policies for old files
- Lambda: Optimize memory allocation

---

## 15. Performance Targets

### 15.1 API Performance

| Endpoint | p50 | p95 | p99 |
|----------|-----|-----|-----|
| GET /tasks | 50ms | 150ms | 300ms |
| POST /tasks | 100ms | 250ms | 500ms |
| PUT /tasks/{id} | 80ms | 200ms | 400ms |

### 15.2 Database Performance

**DynamoDB:**
- Read latency: < 10ms (p99)
- Write latency: < 20ms (p99)
- On-demand capacity mode

---

## 16. Future Enhancements

### 16.1 Phase 2 Features

- Task sharing and collaboration
- Task templates
- Recurring tasks
- Mobile apps (iOS/Android)
- Task categories and tags

### 16.2 Technical Improvements

- GraphQL API
- Real-time updates via WebSocket
- Advanced search
- Task analytics dashboard

---

## 17. Appendices

### 17.1 Glossary

- **Task:** A work item with title, description, and status
- **Attachment:** File uploaded and associated with a task
- **Priority:** Importance level of a task (low, medium, high)

### 17.2 References

- AWS Well-Architected Framework
- AWS ECS Best Practices
- FastAPI Documentation

---
