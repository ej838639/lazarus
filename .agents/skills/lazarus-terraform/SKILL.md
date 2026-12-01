---
name: lazarus-terraform
description: >-
  Edit, format, or validate Lazarus Terraform configuration and review plans
  for its AWS infrastructure, including state and resource changes.
---

# Lazarus Terraform

- Start with `terraform/aws/` and inspect its provider configuration and target
  resources. The Route 53 hosted zone configuration lives separately in
  `terraform/aws_not_tracking/`. Confirm the intended root module and state
  before running commands against either directory.
- From the repo root use `terraform -chdir=terraform/aws fmt -check` and
  `terraform -chdir=terraform/aws validate` for local checks of the main module.
  If validation needs provider initialization, use `init -backend=false` in
  the target directory. Review any generated dependency lockfile diff and
  report if provider installation prevents validation.
- Before a cloud-backed plan, follow `AGENTS.md` and confirm the AWS identity,
  region, backend, and workspace. The main module currently declares
  `us-west-2` in `main.tf`. Review additions, updates, replacements, and
  deletions, including DNS changes and resources that incur charges.
- Keep local state, saved plan files, and private key material out of Git and
  task output. Handle operations that write cloud resources or state within the
  approval boundary in `AGENTS.md`.
