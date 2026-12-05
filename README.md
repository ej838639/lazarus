# Lazarus Project
Learn DevOps by creating and deploying an app. 

**Primary Goal:** Learn how to use DevOps tools and processes.  
**Means to Achieve the Goal**: Build a quiz-creation app.

Let's work together to build out the devops infrastructure for this app! Contact eric.johnson838639@gmail.com if you want to collaborate on this project.

See docs folder for DevOps details and Markdown Any Decision Records (MADR), aka Architectural Decision Records (ADR).

## Learning Objectives
### DevOps Tools Practice
Over-build solution to learn DevOps tools. Implement multiple approaches to every stage of the pipeline to gain experience and understand pros/cons. Automate everything to make it easier to adapt the tool to use at every stage.

### Create Quiz-Creation App
App to easily turn training material into a quiz on your favorite quiz platform. Create questions from key points in training. 

## How to run the app on your computer

### Run the published image from Docker Hub

[Install Docker](https://docs.docker.com/get-docker/) and make sure it is running. Run this command from any directory.

```shell
docker run --pull=always --rm \
  -p 127.0.0.1:3000:80 \
  ej838639/lazarus:latest
```

Open [Lazarus](http://127.0.0.1:3000). Press Ctrl+C to stop it. Docker assigns a container name automatically, so an existing container named `lazarus` can stay in place. Before you run this command a second time, run "docker rm [container ID]".

### Build and run from a local checkout with Docker Compose

Clone the repository and enter its root directory.

```shell
git clone https://github.com/ej838639/lazarus.git
cd lazarus
```

Run this command from the repository root. Compose builds the current checkout and installs its Python dependencies through the Dockerfile.

```shell
docker compose up --build
```

Open [Lazarus](http://127.0.0.1:3000). Press Ctrl+C to stop it.

### Run Flask locally with uv

[Install uv](https://docs.astral.sh/uv/getting-started/installation/) and run these commands from the repository root. uv uses the Python 3.11 version specified in `.python-version` and creates or updates `.venv` from `uv.lock`.

```shell
uv sync --locked
uv run --locked flask --app server.app run --host=127.0.0.1 --port=3000
```

Open [Lazarus](http://127.0.0.1:3000). Press Ctrl+C to stop it.

Use `uv add <package>` for app dependencies and `uv add --dev <package>` for development tools. Commit `pyproject.toml` and `uv.lock` together. Local development and CI use Python 3.11. Docker uses Python 3.10 and installs only runtime dependencies from the same lockfile.

### Verify the local baseline

- Open `/` and `/submit` and confirm both pages load.
- Open `/result` and confirm the sample quiz shows **Merge Sort** as the correct answer. The published image passed this check on a Mac using host port 3001.
- Submit custom text from `/submit`. The form redirects to `/result`, which currently shows the built-in sample regardless of what you submit.

## Pull request checks

GitHub Actions runs Ruff and the app smoke tests when a pull request is opened, reopened, or updated with a commit. In the pull request, open **Checks → Python checks** and expand **Lint Python code** or **Run smoke tests** to see the output. Ruff also annotates affected lines in the pull request when possible.

To run the same checks locally, run these commands from the repository root.

```shell
uv sync --locked
uv run --locked ruff check --isolated --select F server testing
uv run --locked python -m unittest discover -s testing -v
```

### What the Ruff command does

| Part | Purpose |
| --- | --- |
| `uv run --locked` | Runs Ruff in the project environment. uv stops if `uv.lock` is missing or needs an update. |
| `ruff check` | Reports lint violations without editing the code. |
| `--isolated` | Ignores Ruff configuration files, including personal settings, so the same command uses the same settings locally and in CI. |
| `--select F` | Enables the Pyflakes rules, including unused imports (`F401`), undefined names (`F821`), and unused local variables (`F841`). |
| `server testing` | Scans Python files in the `server/` and `testing/` directories. |

### What the unittest command does

| Part | Purpose |
| --- | --- |
| `uv run --locked` | Runs Python in the project environment. uv stops if `uv.lock` is missing or needs an update. |
| `python -m unittest` | Runs Python's built-in `unittest` module as a command. The `-m` switch takes a module name. |
| `discover` | Finds and runs tests in files matching `test*.py` by default, including `test_app.py`. |
| `-s testing` | Sets `testing/` as the starting directory for discovery. `-s` is short for `--start-directory`. |
| `-v` | Enables verbose output so the log shows each test's name and result. |

### Require the check before merging into `main`

1. Push the workflow on a branch and open a pull request into `main`. Wait for **Python checks** to pass once so GitHub can offer it as a required check.
2. In the repository's **Settings → Branches**, edit the branch protection rule for `main`, or create one if needed. If a ruleset already governs `main`, add the requirement to that ruleset.
3. Require a pull request before merging and require status checks to pass. Select **Python checks** from **GitHub Actions**. For a branch protection rule, enable **Do not allow bypassing the above settings**. For a ruleset, set it to **Active** and review its bypass list so that a failing check blocks merging.
4. On a temporary pull request, make a smoke test fail and confirm that GitHub blocks merging. Revert the intentional failure and confirm that the check passes and the CI block clears.

## Docs
[Local Jenkins agent](docs/devops/jenkins/jenkins.md)

[Specification](https://github.com/ej838639/lazarus/blob/main/docs/spec.md)  
[Build Docker Container](https://github.com/ej838639/lazarus/blob/main/docs/devops/docker/docker.md)  
[Create AWS EC2 Instance](https://github.com/ej838639/lazarus/blob/main/docs/devops/aws/ec2_build_container.md)  

## Issues or Requests
Submit at https://github.com/ej838639/lazarus/issues
