"""TaskFlow CDK Stack - All infrastructure resources in a single stack."""

from aws_cdk import (
    CfnOutput,
    Duration,
    RemovalPolicy,
    Stack,
    aws_cloudfront as cloudfront,
    aws_cloudfront_origins as origins,
    aws_cognito as cognito,
    aws_dynamodb as dynamodb,
    aws_ec2 as ec2,
    aws_ecr as ecr,
    aws_ecs as ecs,
    aws_ecs_patterns as ecs_patterns,
    aws_events as events,
    aws_events_targets as targets,
    aws_iam as iam,
    aws_lambda as lambda_,
    aws_logs as logs,
    aws_route53 as route53,
    aws_route53_targets as route53_targets,
    aws_s3 as s3,
    aws_s3_deployment as s3_deployment,
    aws_s3_notifications as s3n,
    aws_sns as sns,
    aws_sns_subscriptions as subscriptions,
)
from constructs import Construct


class TaskFlowStack(Stack):
    """Main TaskFlow infrastructure stack."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # VPC
        vpc = ec2.Vpc(
            self,
            "TaskFlowVpc",
            ip_addresses=ec2.IpAddresses.cidr("172.16.0.0/16"),
            max_azs=2,
            nat_gateways=1,
            restrict_default_security_group=False,
            subnet_configuration=[
                ec2.SubnetConfiguration(
                    name="Public",
                    subnet_type=ec2.SubnetType.PUBLIC,
                    cidr_mask=24,
                ),
                ec2.SubnetConfiguration(
                    name="Private",
                    subnet_type=ec2.SubnetType.PRIVATE_WITH_EGRESS,
                    cidr_mask=24,
                ),
            ],
        )

        # DynamoDB Tables
        tasks_table = dynamodb.Table(
            self,
            "TasksTable",
            table_name="taskflow-tasks",
            partition_key=dynamodb.Attribute(
                name="userId", type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="taskId", type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
            point_in_time_recovery=True,
        )

        tasks_table.add_global_secondary_index(
            index_name="status-dueDate-index",
            partition_key=dynamodb.Attribute(
                name="status", type=dynamodb.AttributeType.STRING
            ),
            sort_key=dynamodb.Attribute(
                name="dueDate", type=dynamodb.AttributeType.STRING
            ),
        )

        preferences_table = dynamodb.Table(
            self,
            "PreferencesTable",
            table_name="taskflow-user-preferences",
            partition_key=dynamodb.Attribute(
                name="userId", type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
        )

        # S3 Bucket for attachments
        attachments_bucket = s3.Bucket(
            self,
            "AttachmentsBucket",
            bucket_name=f"taskflow-attachments-{self.region}-{self.account}",
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
            versioned=True,
            cors=[
                s3.CorsRule(
                    allowed_methods=[
                        s3.HttpMethods.GET,
                        s3.HttpMethods.PUT,
                        s3.HttpMethods.POST,
                    ],
                    allowed_origins=["*"],
                    allowed_headers=["*"],
                    max_age=3600,
                )
            ],
            lifecycle_rules=[
                s3.LifecycleRule(
                    noncurrent_version_expiration=Duration.days(30),
                )
            ],
        )

        # Cognito User Pool
        user_pool = cognito.UserPool(
            self,
            "UserPool",
            user_pool_name="taskflow-users",
            self_sign_up_enabled=True,
            sign_in_aliases=cognito.SignInAliases(email=True),
            auto_verify=cognito.AutoVerifiedAttrs(email=True),
            standard_attributes=cognito.StandardAttributes(
                email=cognito.StandardAttribute(required=True, mutable=True),
                fullname=cognito.StandardAttribute(required=False, mutable=True),
            ),
            password_policy=cognito.PasswordPolicy(
                min_length=12,
                require_lowercase=True,
                require_uppercase=True,
                require_digits=True,
                require_symbols=True,
            ),
            account_recovery=cognito.AccountRecovery.EMAIL_ONLY,
            removal_policy=RemovalPolicy.DESTROY,
        )

        user_pool_client = user_pool.add_client(
            "WebClient",
            user_pool_client_name="taskflow-web",
            auth_flows=cognito.AuthFlow(
                user_password=True,
                user_srp=True,
            ),
            prevent_user_existence_errors=True,
        )

        # ECR Repository
        ecr_repo = ecr.Repository(
            self,
            "ApiRepository",
            repository_name="taskflow-api",
            removal_policy=RemovalPolicy.DESTROY,
            empty_on_delete=True,
        )

        # ECS Cluster
        cluster = ecs.Cluster(
            self,
            "Cluster",
            cluster_name="taskflow-cluster",
            vpc=vpc,
            container_insights_v2=ecs.ContainerInsights.ENABLED,
        )

        # ECS Task Role
        task_role = iam.Role(
            self,
            "TaskRole",
            assumed_by=iam.ServicePrincipal("ecs-tasks.amazonaws.com"),
        )

        tasks_table.grant_read_write_data(task_role)
        preferences_table.grant_read_write_data(task_role)
        attachments_bucket.grant_read_write(task_role)

        # ECS Fargate Service (uses auto-created log group with retention)
        fargate_service = ecs_patterns.ApplicationLoadBalancedFargateService(
            self,
            "ApiService",
            cluster=cluster,
            cpu=512,
            memory_limit_mib=1024,
            desired_count=1,
            task_image_options=ecs_patterns.ApplicationLoadBalancedTaskImageOptions(
                image=ecs.ContainerImage.from_ecr_repository(ecr_repo, "latest"),
                container_port=8000,
                environment={
                    "AWS_REGION": self.region,
                    "DYNAMODB_TASKS_TABLE": tasks_table.table_name,
                    "DYNAMODB_PREFERENCES_TABLE": preferences_table.table_name,
                    "S3_ATTACHMENTS_BUCKET": attachments_bucket.bucket_name,
                    "COGNITO_USER_POOL_ID": user_pool.user_pool_id,
                    "COGNITO_CLIENT_ID": user_pool_client.user_pool_client_id,
                    "COGNITO_REGION": self.region,
                },
                task_role=task_role,
                enable_logging=True,
            ),
            public_load_balancer=True,
            assign_public_ip=False,
        )

        fargate_service.target_group.configure_health_check(
            path="/health",
            healthy_threshold_count=2,
            unhealthy_threshold_count=3,
            interval=Duration.seconds(30),
        )

        # Auto Scaling
        scaling = fargate_service.service.auto_scale_task_count(
            min_capacity=1,
            max_capacity=10,
        )
        scaling.scale_on_cpu_utilization(
            "CpuScaling",
            target_utilization_percent=70,
            scale_in_cooldown=Duration.seconds(60),
            scale_out_cooldown=Duration.seconds(60),
        )

        # SNS Topic for notifications
        notification_topic = sns.Topic(
            self,
            "NotificationTopic",
            topic_name="taskflow-notifications",
        )

        # Lambda Log Groups (created before functions to set retention)
        image_processor_log_group = logs.LogGroup(
            self,
            "ImageProcessorLogGroup",
            log_group_name="/aws/lambda/taskflow-image-processor",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=RemovalPolicy.DESTROY,
        )

        notification_log_group = logs.LogGroup(
            self,
            "NotificationLogGroup",
            log_group_name="/aws/lambda/taskflow-notification-service",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=RemovalPolicy.DESTROY,
        )

        cleanup_log_group = logs.LogGroup(
            self,
            "CleanupLogGroup",
            log_group_name="/aws/lambda/taskflow-data-cleanup",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=RemovalPolicy.DESTROY,
        )

        # Lambda Functions
        # Image Processor Lambda
        image_processor = lambda_.Function(
            self,
            "ImageProcessor",
            function_name="taskflow-image-processor",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="handler.handler",
            code=lambda_.Code.from_asset("../lambdas/image_processor"),
            timeout=Duration.seconds(60),
            memory_size=512,
            environment={
                "DYNAMODB_TASKS_TABLE": tasks_table.table_name,
                "S3_BUCKET": attachments_bucket.bucket_name,
            },
        )
        tasks_table.grant_read_write_data(image_processor)
        attachments_bucket.grant_read_write(image_processor)

        attachments_bucket.add_event_notification(
            s3.EventType.OBJECT_CREATED,
            s3n.LambdaDestination(image_processor),
            s3.NotificationKeyFilter(prefix="attachments/"),
        )

        # Notification Lambda
        notification_lambda = lambda_.Function(
            self,
            "NotificationService",
            function_name="taskflow-notification-service",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="handler.handler",
            code=lambda_.Code.from_asset("../lambdas/notification_service"),
            timeout=Duration.seconds(60),
            memory_size=256,
            environment={
                "DYNAMODB_TASKS_TABLE": tasks_table.table_name,
                "DYNAMODB_PREFERENCES_TABLE": preferences_table.table_name,
                "SNS_TOPIC_ARN": notification_topic.topic_arn,
            },
        )
        tasks_table.grant_read_data(notification_lambda)
        preferences_table.grant_read_data(notification_lambda)
        notification_topic.grant_publish(notification_lambda)

        events.Rule(
            self,
            "DailyNotificationRule",
            schedule=events.Schedule.cron(hour="14", minute="0"),  # 9am EST
            targets=[targets.LambdaFunction(notification_lambda)],
        )

        # Data Cleanup Lambda
        cleanup_lambda = lambda_.Function(
            self,
            "DataCleanup",
            function_name="taskflow-data-cleanup",
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="handler.handler",
            code=lambda_.Code.from_asset("../lambdas/data_cleanup"),
            timeout=Duration.seconds(300),
            memory_size=256,
            environment={
                "DYNAMODB_TASKS_TABLE": tasks_table.table_name,
                "S3_BUCKET": attachments_bucket.bucket_name,
            },
        )
        tasks_table.grant_read_write_data(cleanup_lambda)
        attachments_bucket.grant_delete(cleanup_lambda)

        events.Rule(
            self,
            "WeeklyCleanupRule",
            schedule=events.Schedule.cron(week_day="SUN", hour="7", minute="0"),  # 2am EST
            targets=[targets.LambdaFunction(cleanup_lambda)],
        )

        # Frontend Hosting - S3 + CloudFront
        frontend_bucket = s3.Bucket(
            self,
            "FrontendBucket",
            bucket_name=f"taskflow-frontend-{self.region}-{self.account}",
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        # CloudFront Origin Access Identity
        origin_access_identity = cloudfront.OriginAccessIdentity(
            self,
            "FrontendOAI",
            comment="OAI for TaskFlow frontend",
        )
        frontend_bucket.grant_read(origin_access_identity)

        # API Origin for CloudFront
        api_origin = origins.HttpOrigin(
            fargate_service.load_balancer.load_balancer_dns_name,
            protocol_policy=cloudfront.OriginProtocolPolicy.HTTP_ONLY,
        )

        # CloudFront Access Logs Bucket
        cloudfront_logs_bucket = s3.Bucket(
            self,
            "CloudFrontLogsBucket",
            bucket_name=f"taskflow-cloudfront-logs-{self.region}-{self.account}",
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
            lifecycle_rules=[
                s3.LifecycleRule(
                    expiration=Duration.days(90),
                )
            ],
            object_ownership=s3.ObjectOwnership.BUCKET_OWNER_PREFERRED,
        )

        # CloudFront Distribution
        distribution = cloudfront.Distribution(
            self,
            "FrontendDistribution",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3Origin(
                    frontend_bucket,
                    origin_access_identity=origin_access_identity,
                ),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                cache_policy=cloudfront.CachePolicy.CACHING_OPTIMIZED,
            ),
            additional_behaviors={
                "/api/*": cloudfront.BehaviorOptions(
                    origin=api_origin,
                    viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                    allowed_methods=cloudfront.AllowedMethods.ALLOW_ALL,
                    cache_policy=cloudfront.CachePolicy.CACHING_DISABLED,
                    origin_request_policy=cloudfront.OriginRequestPolicy.ALL_VIEWER,
                ),
                "/health": cloudfront.BehaviorOptions(
                    origin=api_origin,
                    viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                    allowed_methods=cloudfront.AllowedMethods.ALLOW_GET_HEAD,
                    cache_policy=cloudfront.CachePolicy.CACHING_DISABLED,
                ),
            },
            default_root_object="index.html",
            error_responses=[
                cloudfront.ErrorResponse(
                    http_status=404,
                    response_http_status=200,
                    response_page_path="/index.html",
                    ttl=Duration.seconds(0),
                ),
                cloudfront.ErrorResponse(
                    http_status=403,
                    response_http_status=200,
                    response_page_path="/index.html",
                    ttl=Duration.seconds(0),
                ),
            ],
            enable_logging=True,
            log_bucket=cloudfront_logs_bucket,
            log_file_prefix="cloudfront/",
        )

        # Deploy frontend assets
        s3_deployment.BucketDeployment(
            self,
            "FrontendDeployment",
            sources=[s3_deployment.Source.asset("../frontend/dist")],
            destination_bucket=frontend_bucket,
            distribution=distribution,
            distribution_paths=["/*"],
        )

        # Route 53 Private Hosted Zone - import existing zone by ID
        hosted_zone = route53.HostedZone.from_hosted_zone_attributes(
            self,
            "TaskFlowZone",
            hosted_zone_id="Z1044868L093L0P18TFH",
            zone_name="taskflow.com",
        )

        # DNS Record for frontend (app.taskflow.com) - CNAME to CloudFront
        route53.CnameRecord(
            self,
            "FrontendDnsRecord",
            zone=hosted_zone,
            record_name="app",
            domain_name=distribution.distribution_domain_name,
            ttl=Duration.minutes(5),
        )

        # DNS Record for API (api.taskflow.com) - CNAME to CloudFront
        route53.CnameRecord(
            self,
            "ApiDnsRecord",
            zone=hosted_zone,
            record_name="api",
            domain_name=distribution.distribution_domain_name,
            ttl=Duration.minutes(5),
        )

        # DNS Record for root domain (taskflow.com) - A record alias to CloudFront
        route53.ARecord(
            self,
            "RootDnsRecord",
            zone=hosted_zone,
            target=route53.RecordTarget.from_alias(
                route53_targets.CloudFrontTarget(distribution)
            ),
        )

        # Outputs
        CfnOutput(self, "VpcId", value=vpc.vpc_id)
        CfnOutput(self, "ApiUrl", value=fargate_service.load_balancer.load_balancer_dns_name)
        CfnOutput(self, "UserPoolId", value=user_pool.user_pool_id)
        CfnOutput(self, "UserPoolClientId", value=user_pool_client.user_pool_client_id)
        CfnOutput(self, "EcrRepositoryUri", value=ecr_repo.repository_uri)
        CfnOutput(self, "AttachmentsBucketName", value=attachments_bucket.bucket_name)
        CfnOutput(self, "TasksTableName", value=tasks_table.table_name)
        CfnOutput(self, "PreferencesTableName", value=preferences_table.table_name)
        CfnOutput(self, "FrontendUrl", value=f"https://{distribution.distribution_domain_name}")
        CfnOutput(self, "FrontendBucketName", value=frontend_bucket.bucket_name)
        CfnOutput(self, "RootDomain", value="taskflow.com")
        CfnOutput(self, "AppDomain", value="app.taskflow.com")
        CfnOutput(self, "ApiDomain", value="api.taskflow.com")
