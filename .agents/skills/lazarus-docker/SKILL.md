---
name: lazarus-docker
description: >-
  Build, run, or troubleshoot the Lazarus container with Docker Compose,
  or prepare and verify an amd64 and arm64 image with Docker Buildx.
---

# Lazarus Docker

Read `docs/devops/docker/docker.md` for the build and release procedure.
Inspect `Dockerfile` and `compose.yaml` for the current build and port settings.
The image uses Waitress on container port 80 and installs runtime dependencies
from `uv.lock`. Compose binds the app to `127.0.0.1:3000` on the host.

## Local verification

1. From the repo root, run `docker compose config --quiet`, then build and run
   the current checkout with `docker compose up --build`.
2. Check `/`, `/submit`, and `/result` against the README's baseline. On failure,
   inspect `docker compose ps` and `docker compose logs app`. If the host port
   is occupied, identify the listener before choosing a temporary alternate port.
3. Stop the container you started after verification.

## Multi-platform release

Use the dedicated Buildx builder and the `linux/amd64,linux/arm64` targets from
the runbook. Verify the destination tag and follow `AGENTS.md` before publishing.
After an approved push, run `docker buildx imagetools inspect` on the published
tag and confirm both platforms are present. A local Compose build verifies the
architecture it ran on.
