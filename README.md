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

### Run Flask directly with Python

With Python 3.11 installed, run these commands from the repository root on macOS or Linux.

```shell
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m flask --app server.app run --host=127.0.0.1 --port=3000
```

Open [Lazarus](http://127.0.0.1:3000). Press Ctrl+C to stop it.

### Verify the local baseline

- Open `/` and `/submit` and confirm both pages load.
- Open `/result` and confirm the sample quiz shows **Merge Sort** as the correct answer. The published image passed this check on a Mac using host port 3001.
- Submit custom text from `/submit`. The form redirects to `/result`, which currently shows the built-in sample regardless of what you submit.

## Docs
[Specification](https://github.com/ej838639/lazarus/blob/main/docs/spec.md)  
[Build Docker Container](https://github.com/ej838639/lazarus/blob/main/docs/devops/docker/docker.md)  
[Create AWS EC2 Instance](https://github.com/ej838639/lazarus/blob/main/docs/devops/aws/ec2_build_container.md)  

## Issues or Requests
Submit at https://github.com/ej838639/lazarus/issues
