---
name: lazarus-aws
description: >-
  Inspect or troubleshoot Lazarus on AWS, including the EC2 container, load
  balancer target health, ACM certificates, and Route 53 DNS.
---

# Lazarus AWS

For live diagnostics, confirm the AWS CLI profile and account with
`aws sts get-caller-identity --profile <profile>`. Use the intended profile
consistently and confirm the region for regional services. Compare the target
with the repo's `terraform/aws/main.tf` when troubleshooting resources managed
by that configuration.

Use the runbook for the affected layer under `docs/devops/aws/`.

| Symptom | Evidence to gather | Runbook |
| --- | --- | --- |
| App unavailable on EC2 | Instance status, container status, app response on the instance | `ec2_build_container.md` |
| Load balancer or HTTPS failure | Listener, target health and health check settings, ACM certificate status, endpoint response | `load_balancer_https.md` |
| DNS failure | Authoritative hosted zone, record target, and actual DNS answer | `dns_route53.md` |

Start with read-only diagnostics. For resources managed by Terraform, compare
the live configuration with HCL and prefer changes through Terraform so the
configuration stays aligned. Follow `AGENTS.md` before making cloud changes.
