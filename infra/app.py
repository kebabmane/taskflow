#!/usr/bin/env python3
"""CDK app entry point for TaskFlow infrastructure."""

import os

import aws_cdk as cdk
from cdk_nag import AwsSolutionsChecks, NagSuppressions

from taskflow_stack import TaskFlowStack

app = cdk.App()

# Add cdk-nag security checks
cdk.Aspects.of(app).add(AwsSolutionsChecks(verbose=True))

env = cdk.Environment(
    account=os.environ.get("CDK_DEFAULT_ACCOUNT"),
    region=os.environ.get("CDK_DEFAULT_REGION", "us-east-1"),
)

stack = TaskFlowStack(
    app,
    "TaskFlowStack",
    env=env,
    description="TaskFlow - Simple Task Management Application",
)

# Suppress known acceptable findings for development
# TODO: Address these for production deployment
NagSuppressions.add_stack_suppressions(
    stack,
    [
        {"id": "AwsSolutions-IAM4", "reason": "AWS managed policies acceptable for this workload"},
        {"id": "AwsSolutions-IAM5", "reason": "Wildcard permissions required for S3 object operations"},
        {"id": "AwsSolutions-L1", "reason": "Using Python 3.12 which is recent and supported"},
        {"id": "AwsSolutions-CFR4", "reason": "Using default CloudFront certificate for development"},
        {"id": "AwsSolutions-CFR5", "reason": "Origin protocol policy acceptable for internal ALB"},
        {"id": "AwsSolutions-CFR7", "reason": "Using OAI for S3 origin access control"},
        {"id": "AwsSolutions-SNS3", "reason": "SNS topic used for internal alerts only"},
        {"id": "AwsSolutions-VPC7", "reason": "VPC Flow Logs not required for development - enable for production"},
        {"id": "AwsSolutions-S1", "reason": "S3 access logs not required for development - enable for production"},
        {"id": "AwsSolutions-S10", "reason": "SSL enforcement to be added for production"},
        {"id": "AwsSolutions-COG3", "reason": "Advanced security mode to be enabled for production"},
        {"id": "AwsSolutions-ELB2", "reason": "ALB access logs not required for development - enable for production"},
        {"id": "AwsSolutions-EC23", "reason": "Public ALB requires 0.0.0.0/0 access - restrict via WAF"},
        {"id": "AwsSolutions-ECS2", "reason": "Environment variables acceptable for non-sensitive config"},
    ],
)

app.synth()
