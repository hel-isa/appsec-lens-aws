# AWS deployment starter

- Runtime: ECS Fargate service for FastAPI container
- PostgreSQL: Amazon RDS PostgreSQL
- Raw zone: MongoDB Atlas or self-managed MongoDB on AWS
- Scheduling: EventBridge Scheduler rule per connector
- Secrets: AWS Secrets Manager
- Monitoring: CloudWatch logs and metrics

Suggested schedules:
- Sonatype IQ: `rate(1 hour)`
- Polaris: `rate(1 hour)`
- GHAS: `rate(30 minutes)`
- CNAPP: `rate(4 hours)`
