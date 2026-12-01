# Lazarus

## Learning Objectives

Lazarus is primarily a DevOps learning project. Developing the user's engineering knowledge is as important as implementing functional solutions.

When implementing a new capability:

- Explain the underlying concepts and their purpose.
- Describe the proposed implementation before making substantial changes.
- Explain significant commands, configuration parameters, and command-line switches.
- Discuss relevant alternatives and engineering tradeoffs.
- Make incremental, reviewable changes.
- Provide commands that the user can execute independently.
- Run applicable tests and report the results.
- Explain how the user can independently verify the implementation.
- Do not commit, push, deploy, or provision cloud infrastructure without explicit authorization.

## Work boundaries

- For implementation requests, make in-scope repository edits and run relevant
  local checks. Preserve unrelated changes already in progress.
- For questions and recommendations, inspect and explain. Make edits when I ask
  for implementation.
- Get my explicit approval before committing, pushing, merging, publishing an
  image, or changing GitHub repository settings.
- Get my explicit approval before running Terraform against an AWS account or
  taking any action that changes cloud resources, DNS, IAM, or Terraform state.
  Identify the account, region where applicable, and expected impact.
- Keep credentials, private keys, and Terraform state out of Git and task output.

## Project conventions

- Use uv project mode. Update `pyproject.toml` and `uv.lock` together for
  dependency changes.
- Preserve Python 3.11 for local development, container, and CI unless the task changes that baseline.
- Use the commands in [README.md](README.md) and the
  [PR workflow](.github/workflows/pull-request.yml) for Python checks.
  Update the commands in [README.md](README.md) when the task changes user-facing operations.
- Update the relevant runbook in [docs/devops/](docs/devops/) when an
  operator-facing procedure changes. Record significant architecture decisions
  in [docs/madr/decisions/](docs/madr/decisions/).

## Verification

- For Python changes, run the repository's Ruff and unittest checks.
- For Docker changes, validate the Compose configuration and smoke-test the app
  locally when Docker is available.
- For Terraform changes, confirm the target directory and run formatting and
  validation checks where available.
- Summarize what changed, what you verified, and any checks you could not run.
