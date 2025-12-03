#!/usr/bin/env python3
"""CDK app entry point for TaskFlow infrastructure."""

import os

import aws_cdk as cdk

from taskflow_stack import TaskFlowStack

app = cdk.App()

env = cdk.Environment(
    account=os.environ.get("CDK_DEFAULT_ACCOUNT"),
    region=os.environ.get("CDK_DEFAULT_REGION", "us-east-1"),
)

TaskFlowStack(
    app,
    "TaskFlowStack",
    env=env,
    description="TaskFlow - Simple Task Management Application",
)

app.synth()
