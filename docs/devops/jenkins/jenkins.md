# Local Jenkins controller and agent

The controller schedules builds; the agent executes them. This lab uses one
static Docker agent, separate from the controller, with Java 21, Git, Python
3.11, and uv 0.9.7. Keep the controller's built-in executor count at zero.
The `jdk21` base tag and Python 3.11 patch release can change on rebuild;
pin image digests and the Python patch version when exact reproducibility is needed.

## Start Docker Desktop and the Jenkins controller

Open Docker Desktop and wait until its engine is running. Verify it from your
terminal:

```shell
docker info
docker ps -a --filter name=lazarus-jenkins
```

If the controller already exists, start it with `docker start lazarus-jenkins`
(or leave it running). Otherwise, run this command once from any directory:

```shell
docker run --detach \
  --name lazarus-jenkins \
  --restart unless-stopped \
  --publish 127.0.0.1:8080:8080 \
  --volume lazarus-jenkins-home:/var/jenkins_home \
  jenkins/jenkins:lts-jdk21
```

| Option | Purpose |
| --- | --- |
| `--detach` | Runs the controller in the background. |
| `--name` | Gives the container a predictable name for later commands. |
| `--restart unless-stopped` | Restarts it when Docker restarts, unless you explicitly stopped it. |
| `--publish 127.0.0.1:8080:8080` | Makes Jenkins available on your Mac's localhost port 8080. |
| `--volume` | Preserves configuration, plugins, and jobs in a named Docker volume. |
| `lts-jdk21` | Selects Jenkins LTS with Java 21 included; no host Java installation is required. |

The LTS tag follows new releases. The controller's volume persists independently
of the container. Use `docker stop lazarus-jenkins` and
`docker start lazarus-jenkins` for normal stop/start; repeating `docker run`
with an existing name causes a name conflict.

## Unlock Jenkins

Open <http://localhost:8080/>. Initial startup may take a minute. For a new
controller, retrieve the initial unlock password in your own terminal:

```shell
docker exec lazarus-jenkins cat /var/jenkins_home/secrets/initialAdminPassword
```

`docker exec` runs the command inside the existing container. Paste the result
into the **Unlock Jenkins** page; keep it out of Git and chat.

1. Select **Install suggested plugins**.
2. Create your administrator account and save its password privately.
3. Set the Jenkins URL to `http://localhost:8080/`.
4. Finish the setup wizard.

For an already configured controller, sign in with your administrator account
instead. The initial unlock password, your administrator account password, and
the agent connection secret used later serve different purposes.

## Prepare the controller

The controller manages Jenkins and schedules work. An **executor** is a slot
for running a build. Set the controller's executor count to zero so build
commands run on a separate agent.

1. Open **Manage Jenkins → Nodes → Built-In Node → Configure**.
   If you cannot find the menu, open <http://localhost:8080/manage/> or go
   directly to the nodes list at <http://localhost:8080/computer/>.
2. Set **Number of executors** to **0**.
3. Click **Save**, then reopen **Configure** and confirm the value is still **0**.

If access is denied, sign in with the administrator account created during setup.
The controller can remain online with zero executors. Builds will queue until
an eligible agent is connected, and the built-in-node warning should clear
after refreshing.

Verify persistence by restarting the controller:

```shell
docker restart lazarus-jenkins
```

When the UI is available again, confirm your administrator login works, the
setup wizard does not reappear, and the built-in node still has zero executors.

## Prepare the build agent

The following sections build and connect a separate Linux container with:

- Java 21 for the Jenkins agent process.
- Git for checking out the repository.
- Python 3.11 and uv 0.9.7 for Lazarus's existing CI commands.
- One executor and the label `lazarus-python` for selecting this agent in a pipeline.

Use the repository's `jenkins/agent/Dockerfile` to install these tools in the
image. The agent will connect to the controller over a shared Docker network
using WebSocket and its own node-specific secret. No administrator password
is needed in the agent container.

## Build the agent image

From the repository root:

```shell
docker build --tag lazarus-jenkins-agent:local jenkins/agent
docker run --rm --entrypoint sh lazarus-jenkins-agent:local -c \
  'java -version && git --version && python3.11 --version && uv --version'
```

`--tag` names the local image. The final argument is the build context.
`--entrypoint sh` runs a tool check instead of connecting to Jenkins, and
`--rm` removes that temporary container when it exits. The image runs as the
unprivileged `jenkins` user. Python is installed through uv for that user.

## Connect the controller to a Docker network

These commands assume the existing controller is named `lazarus-jenkins`.
Check `docker ps` and substitute its actual name if necessary.

```shell
docker network create lazarus-ci-jenkins
docker network connect lazarus-ci-jenkins lazarus-jenkins
```

Run these once. On subsequent sessions, use `docker network inspect lazarus-ci`
to check membership instead. A user-defined network lets the agent resolve the
controller by container name. Inside the agent, `localhost` means the agent
itself, so the connection URL will be `http://lazarus-jenkins:8080/`.
Your browser continues to use `http://localhost:8080/`.

## Register the node in Jenkins

Open <http://localhost:8080/computer/> and select **New Node**:

| Field | Value |
| --- | --- |
| Node name | `lazarus-python-agent` |
| Type | Permanent Agent |
| Number of executors | `1` |
| Remote root directory | `/home/jenkins/agent` |
| Labels | `lazarus-python` |
| Usage | Only build jobs with label expressions matching this node |
| Launch method | Launch agent by connecting it to the controller |
| Availability | Keep this agent online as much as possible |

Save and open the node's page. It will be offline until the container connects.
Copy only the secret from the displayed connection instructions. Do not paste
the secret into a tracked file or chat.

## Start the agent

Run the following in your Mac's zsh terminal. The prompt hides your input, and
the value is not embedded in your shell history. Docker administrators can
still inspect container environment variables; this is a local learning setup.

```shell
read -rs 'JENKINS_SECRET?Paste the agent secret, then press Enter: '
echo
export JENKINS_SECRET
docker run --detach \
  --name lazarus-python-agent \
  --restart unless-stopped \
  --network lazarus-ci \
  --env JENKINS_URL=http://lazarus-jenkins:8080/ \
  --env JENKINS_AGENT_NAME=lazarus-python-agent \
  --env JENKINS_AGENT_WORKDIR=/home/jenkins/agent \
  --env JENKINS_WEB_SOCKET=true \
  --env JENKINS_SECRET \
  --volume lazarus-jenkins-agent-work:/home/jenkins/agent \
  lazarus-jenkins-agent:local
unset JENKINS_SECRET
```

WebSocket uses the controller's HTTP port; no agent port 50000 or host port
mapping is needed. The named volume preserves build workspaces. This agent has
no Docker socket or controller home mount; it is ready for Python CI, not Docker
image builds. A static agent is simpler to learn; disposable agents provide
cleaner workspaces and stronger separation between builds later.

## Verify the connection

Refresh the node page and confirm it is online with one idle executor. The
built-in node should still have zero executors. To inspect connection errors:

```shell
docker logs --tail 50 lazarus-python-agent
```

### Create the temporary Pipeline job

A **job** is a saved build configuration; a **build** is one execution of that
job. "Temporary" is our intended use, not a Jenkins job type or setting. This
job stays in Jenkins until you delete it. It checks the agent without checking
out Lazarus or requiring a Jenkinsfile in Git.

1. Open the Jenkins dashboard at <http://localhost:8080/> and sign in.
2. Click **New Item**. If you cannot find it, open
   <http://localhost:8080/view/all/newJob> directly.
3. Under **Enter an item name**, type `lazarus-agent-check`.
4. Select **Pipeline** (not **Freestyle project** or **Multibranch Pipeline**).
5. Click **OK** to open the job configuration page.
6. Optionally enter a description such as `Temporary check of the local Python agent`.
7. Leave build triggers unchecked; you will run this job manually.
8. Scroll to the **Pipeline** section. Set **Definition** to **Pipeline script**.
   Do not select **Pipeline script from SCM** for this check.
9. Paste the following into the **Script** editor. Leave **Use Groovy Sandbox**
   checked if that option is shown.

```groovy
pipeline {
    agent { label 'lazarus-python' }
    options { timeout(time: 2, unit: 'MINUTES') }
    stages {
        stage('Verify agent tools') {
            steps {
                sh 'whoami && java -version && git --version && python3.11 --version && uv --version'
            }
        }
    }
}
```

10. Click **Save**. Jenkins opens the job page at
    <http://localhost:8080/job/lazarus-agent-check/>.

The `agent` label selects the node you registered earlier. The `sh` step runs
shell commands on that agent. `&&` stops the command sequence if a check fails;
the two-minute timeout limits execution after the agent is allocated.

### Run the job and inspect the result

1. Open the Jenkins dashboard at <http://localhost:8080/>. If you are on a
   settings or node page, click **Dashboard** in the breadcrumb navigation to
   return there.
2. Find `lazarus-agent-check` in the dashboard's jobs table and click its name
   to open the job page. If you are viewing a filtered list, select the **All**
   view first. You can also open the job directly at
   <http://localhost:8080/job/lazarus-agent-check/>.
3. Confirm the page heading identifies `lazarus-agent-check`. This is the job
   page, where you can configure the job, start builds, and view build history.
   Clicking **Save** after creating the job should also take you to this page.
4. In the job page's action menu, click **Build Now** once.
5. Find the new run under **Build History** or the builds list. The first run
   will normally be **#1**. A queued run is waiting for an available agent.
6. Click the build number, then **Console Output**. For the first run, the
   direct link is <http://localhost:8080/job/lazarus-agent-check/1/console>.
7. Wait for the run to finish and confirm the output includes:

   - `Running on lazarus-python-agent` (followed by its workspace path).
   - `jenkins` from `whoami`, confirming the build runs as the agent user.
   - Java 21, a Git version, Python 3.11.x, and uv 0.9.7.
   - `Finished: SUCCESS`.

This verifies Jenkins scheduling and tool availability. It does not yet run
Lazarus's lint or application tests. You can use **Configure** on the job page
to edit the script and **Build Now** to run it again.

If **Pipeline** is missing from the New Item page, check **Manage Jenkins →
Plugins → Installed plugins** for Pipeline support. Install the **Pipeline**
plugin from **Available plugins** if it was omitted during initial setup,
then return to New Item. If the name already exists, open the existing job
and inspect its configuration rather than creating another job with that name.

If the build stays queued, check that the label matches and the node is online.
If connection is refused, check that both containers are running and attached
to `lazarus-ci`. An authentication error usually means the node name or secret
does not match. After correcting startup settings, recreate only the agent
container; retain its workspace volume and controller volume.

For normal stop/start, use `docker stop lazarus-python-agent` and
`docker start lazarus-python-agent`; do not repeat `docker run` with an existing name.

### Remove the temporary job when finished

Once you have recorded the successful result, open the `lazarus-agent-check`
job page, select **Delete Pipeline** (or **Delete Project**, depending on the
UI), and confirm. This removes the job and its build history; it does not
delete the registered agent, its Docker container, or the controller. You can
also keep the job for later troubleshooting.

Next, add a repository Jenkinsfile that checks out Lazarus and runs the same
`uv sync --locked`, Ruff, and unittest commands documented in the README.

References: [Jenkins agents](https://www.jenkins.io/doc/book/using/using-agents/),
[official agent images](https://github.com/jenkinsci/docker-agents).
