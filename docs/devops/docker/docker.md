# Docker commands

## Build and run locally

Start Docker Desktop and run this command from the repository root.

```shell
docker compose up --build
```

Compose uses the project's [Dockerfile](../../../Dockerfile), which installs runtime dependencies from `uv.lock` and runs Waitress on port 80 inside the container. Open [Lazarus](http://127.0.0.1:3000) and press Ctrl+C to stop it.

## Publish an image for AMD64 and ARM64

The dedicated builder uses the `docker-container` driver to build both targets. Create it once and reuse it for future releases. Choose it explicitly when building to keep using your existing default builder for other commands. See the [Docker multi-platform build guide](https://docs.docker.com/build/building/multi-platform/).

```shell
docker buildx create --name lazarus-builder \
  --driver docker-container --bootstrap
```

From the repository root, sign in to Docker Hub with an account that can push to `ej838639/lazarus`. Build and push both variants under the `latest` tag.

```shell
docker login
docker buildx build --builder lazarus-builder \
  --platform linux/amd64,linux/arm64 \
  -t ej838639/lazarus:latest --push .
```

`--push` publishes both variants and their shared image index directly to Docker Hub. Docker selects the matching variant when someone pulls the tag.

## Verify the published image

Inspect the tag on Docker Hub. Look for both `linux/amd64` and `linux/arm64` under `Manifests`. Entries labeled `attestation-manifest` may show `unknown/unknown` because they contain build metadata. See the [`imagetools inspect` reference](https://docs.docker.com/reference/cli/docker/buildx/imagetools/inspect/).

```shell
docker buildx imagetools inspect ej838639/lazarus:latest
```

Smoke-test each variant by running the commands below one at a time. For each one, open [the sample quiz](http://127.0.0.1:3001/result), confirm **Merge Sort** is shown as the correct answer, and press Ctrl+C before starting the next command. Running the other architecture requires emulation or a machine that supports it natively.

```shell
docker run --pull=always --rm --platform linux/amd64 \
  -p 127.0.0.1:3001:80 ej838639/lazarus:latest

docker run --pull=always --rm --platform linux/arm64 \
  -p 127.0.0.1:3001:80 ej838639/lazarus:latest
```
