---
name: local-docker-compose-webapp-maintenance
description: "Maintain local Docker Compose web applications: recover stopped stacks, configure autostart, inspect compose ownership, apply restart policies, and verify with container/HTTP checks."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [docker, docker-compose, local-webapp, autostart, maintenance]
    created_by: agent
---

# Local Docker Compose Webapp Maintenance

Use this skill when Ryan says a local Dockerized web system is off/down, asks for containers to start automatically, or needs a small local Compose stack verified after reboot/suspend/Docker restart.

## Principles

- Evidence first: inspect containers, compose labels, logs/status, and HTTP routes before claiming the system is back.
- Prefer minimal recovery: if containers already exist, use `docker compose start` instead of rebuilding.
- Autostart has two parts: persistent Compose file policy and immediate policy on already-created containers.
- Do not treat `health=none` as failure for a frontend unless there is a healthcheck expected; verify frontend with HTTP.

## Recovery workflow for a stopped local stack

1. List containers and ports:

   ```bash
   docker ps -a --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}'
   ```

2. Find the Compose project directory/config from container labels:

   ```bash
   docker inspect <container> --format '{{.Name}} {{ index .Config.Labels "com.docker.compose.project.working_dir"}} {{ index .Config.Labels "com.docker.compose.project.config_files"}}'
   ```

3. Start existing services from the project directory:

   ```bash
   docker compose start
   docker compose ps
   ```

4. Wait for healthchecks, then verify app routes:

   ```bash
   docker compose ps
   docker inspect <container> --format '{{.Name}} status={{.State.Status}} health={{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}'
   curl -sS -o /dev/null -w 'HTTP %{http_code}\n' http://127.0.0.1:<port>/
   ```

## Configure automatic startup

1. Edit `docker-compose.yml` and add to each long-running service:

   ```yaml
   restart: unless-stopped
   ```

   Example:

   ```yaml
   services:
     db:
       image: postgres:16-alpine
       restart: unless-stopped

     backend:
       build:
         context: ./backend
       restart: unless-stopped

     frontend:
       build:
         context: ./frontend
       restart: unless-stopped
   ```

2. Validate rendered Compose config:

   ```bash
   docker compose config >/tmp/compose-rendered.yml
   grep -n 'restart:' /tmp/compose-rendered.yml
   ```

3. Apply the same policy immediately to existing containers. This matters because editing the Compose file alone does not update already-created containers unless they are recreated:

   ```bash
   docker update --restart unless-stopped <container1> <container2> <container3>
   ```

4. Confirm Docker itself starts with the OS:

   ```bash
   systemctl is-enabled docker || true
   systemctl is-active docker || true
   ```

5. Verify restart policies and runtime state:

   ```bash
   docker inspect <container> --format '{{.Name}} restart={{.HostConfig.RestartPolicy.Name}} status={{.State.Status}} health={{if .State.Health}}{{.State.Health.Status}}{{else}}none{{end}}'
   ```

6. Verify the user-facing HTTP route:

   ```bash
   curl -sS -o /dev/null -w 'frontend HTTP %{http_code}\n' http://127.0.0.1:<port>/
   ```

## Verification checklist

Before saying the system is back or autostart is configured, confirm:

- `docker compose config` exits 0.
- The rendered config contains the expected `restart: unless-stopped` entries.
- `docker inspect` shows `restart=unless-stopped` for each existing service container.
- DB/backend containers with healthchecks are `healthy`.
- Frontend container is `running`; if it has no healthcheck, verify via HTTP 200.
- Key application routes return HTTP 200.
- `systemctl is-enabled docker` is `enabled` and `systemctl is-active docker` is `active` when systemd manages Docker on the host.

## Recovery from Docker metadata corruption

If Docker 29 lists nameless containers and logs `RW layer ... not found` or `RWLayer ... is unexpectedly nil`:

1. Confirm persistent volumes still exist and back up the database volume before changing Docker metadata.
2. Try native removal/pruning first. If the API returns `No such container` for IDs that still appear in `docker ps -a`, stop `dockerd`.
3. Archive `/var/lib/docker/containers` and recreate it empty with root ownership/mode; never remove `/var/lib/docker/volumes`.
   - If the operator has no passwordless `sudo` but belongs to the rootful `docker` group, do not edit metadata while `dockerd` is running. After explicit approval, use a short-lived privileged container only to submit a host `systemd-run` oneshot through `chroot /host`; the host unit must stop Docker, archive/move the containers directory, recreate it as `root:root` mode `0710`, start Docker, and write a completion marker. Verify the archive and marker before continuing. This is a root-equivalent fallback and always requires explicit user authorization.
4. Restart `dockerd` and confirm `Containers=0` before recreating the Compose stack.
5. If build fails with `parent snapshot ... does not exist`, run `docker builder prune -af`; this removes build cache, not named volumes.
6. Check build-context size. Add a minimal `.dockerignore` for local backups, virtualenvs, caches, reports, and temporary files before rebuilding.
7. Rebuild and verify Compose health, backend health endpoint, frontend HTTP from WSL, and `curl.exe` from Windows.

When WSL is not booted with systemd, `restart: unless-stopped` only restarts containers after `dockerd` starts; it does not start the daemon after WSL itself restarts.

## Pitfalls

- Do not claim autostart is configured after only changing the Compose file. Existing containers retain old restart policies until `docker update --restart ...` or recreate.
- `docker compose up -d` may be flagged by the agent runtime as a long-lived server/watch command. If the stack already exists, `docker compose start` plus direct verification is usually enough.
- Avoid unnecessary `--force-recreate` when the task is only to set restart policy; `docker update` is lower risk.
- Never wipe `/var/lib/docker` wholesale to fix orphaned container records; preserve and back up named volumes.
- Logs from before the restart may show historical errors. Use current container status, fresh healthchecks, and fresh HTTP checks to decide whether recovery succeeded.
