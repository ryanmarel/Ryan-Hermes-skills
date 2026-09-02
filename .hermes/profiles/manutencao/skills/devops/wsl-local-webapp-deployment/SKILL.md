---
name: wsl-local-webapp-deployment
description: Use when installing local web apps into Ubuntu WSL safely.
---

# WSL Local Web Application Deployment

Use this skill when deploying a Node/React, Python, or similar local web application from Windows into Ubuntu WSL, especially when the durable application copy must live in the Linux filesystem and remain reachable from Windows through `localhost`.

## Core deployment contract

1. Keep the runnable checkout under the Linux home directory, such as `~/app-name`; do not run the durable installation from `/mnt/c`.
2. Treat source code, environment, database, encryption keys, logs, and generated artifacts as separate classes:
   - source may be synchronized;
   - `.env`, database, keys, logs, and runtime data must survive every setup run;
   - secrets are created or entered locally and are never copied into reports.
3. Make setup idempotent and prove it by running it twice while comparing persistent-file hashes, inodes, ownership, and modes.
4. Verify from both sides: WSL loopback and Windows `localhost`.
5. Finish with an explicit state: running intentionally or stopped with no application listeners/processes.

## Safe synchronization from Windows/DrvFS

Windows-mounted sources commonly expose permissive synthetic modes. Never let `rsync -a` copy those permissions unchanged into the Linux installation.

- Refuse an install destination under `/mnt/`.
- Create and re-assert the installation root mode explicitly (`0700` is the conservative default for a single-user local app).
- Use `rsync` exclusions for runtime state and `--no-perms` or an explicit `--chmod` policy.
- Exclude the repository root with `--exclude '/.git'`; this covers both a normal `.git/` directory and the `.git` pointer file used by linked worktrees.
- After synchronization, verify and safely remove only a known Git metadata residue; never delete an arbitrary user file merely because it is named `.git`.
- Normalize source-tree modes after sync. Keep directories non-writable by group/others, ordinary files non-executable, and only intended scripts executable.
- Re-check the actual installed tree, not just `var/`: a `0600` key does not make the installation safe if a writable parent lets another user replace startup scripts or rename the secret directory.
- Apply runtime-data modes separately: runtime directory `0700`; `.env`, SQLite, keys, and private logs `0600`.
- Dependencies may need executable files under `node_modules/.bin`; do not blindly chmod every file to `0600` after `npm ci`.

## Persistent-state preservation

Before synchronization:

1. inventory `.env`, database, key, and runtime logs;
2. create a conservative backup when state already exists;
3. exclude persistent paths from destructive synchronization;
4. create `.env` from a non-secret example only when absent;
5. never regenerate a key for an existing encrypted database;
6. after setup, compare hashes/inodes and modes without printing secret contents.

A rollback plan should identify the source checkout, backup location, installed commit/version, and exact persistent files to restore.

## Environment-file handling

Do not `source .env` in an operational launcher. Even a file that appears to contain assignments is shell code.

- Parse an explicit allowlist of application variables.
- Reject unknown names, duplicates, shell-control variables (`PATH`, `BASH_ENV`, etc.), malformed lines, command substitutions, and unsupported quoting.
- Export parsed values without `eval`.
- Validate typed values again inside the application.
- Keep `.env.example` non-secret and deterministic.

## Configurable ports must be end-to-end

If `PORT` is configurable, every consumer must derive from the same validated value:

- backend listener;
- launcher readiness/health URL;
- frontend development proxy;
- displayed URLs and documentation;
- smoke-test probes.

Either support alternate ports end-to-end or reject/document a fixed port. A backend on one port with a hard-coded health probe or Vite proxy on another is not configurable.

Treat an explicit project-root argument literally. Keep any `cwd`/workspace inference in the no-argument default path; do not rewrite an explicit path based only on a basename such as `server`.

## Setup and start scripts

### Setup

A setup script should:

- use `#!/usr/bin/env bash` and `set -Eeuo pipefail`;
- verify the expected WSL distro and current user context;
- verify required runtime versions;
- install dependencies reproducibly (`npm ci`, lockfile equivalent);
- build before declaring installation ready;
- preserve runtime state and normalize permissions;
- print Windows and WSL access URLs without secrets.

If native dependencies exist, verify the Linux build toolchain needed for compilation rather than assuming prebuilt Windows artifacts can be reused.

### Start

A start script should:

- locate its root from the script path;
- parse the environment allowlist safely;
- start each service with owned PIDs/process groups;
- bound readiness on the real health endpoint;
- distinguish requested `SIGINT`/`SIGTERM` shutdown from an unexpected child death;
- exit cleanly for requested teardown but return non-zero if a child dies spontaneously;
- terminate the entire owned tree and leave no Linux listener.

## Smoke and teardown verification

Verify the running application with real evidence:

- health JSON and database readiness;
- SSE/event stream receives the expected event/data;
- authoritative API count (for example, ten fleet records);
- browser renders the expected UI and console remains clean;
- Windows can reach `localhost`; document the WSL IP fallback if forwarding is unavailable.

Then test both lifecycle paths:

1. requested termination: clean shutdown, no false child-death error;
2. injected child death: non-zero launcher exit and cleanup of siblings.

Postconditions:

- no matching Linux listeners (`ss`) or owned processes;
- Windows HTTP probes fail after shutdown;
- a later restart can bind the same ports.

Windows may temporarily show a `wslrelay.exe` listener after Linux teardown. Do not kill `wslrelay` or terminate the distro indiscriminately. First prove Linux has no listener, check whether Windows HTTP actually connects, retry a normal bind, and report relay-only residue separately from an application process leak.

## Review checklist

- [ ] Linux-home destination; `/mnt` destination rejected.
- [ ] Source came from the intended commit/worktree, not a stale checkout.
- [ ] `.git` directory and worktree pointer file excluded.
- [ ] DrvFS modes not preserved; root and full tree audited.
- [ ] `.env`/DB/key/logs preserved and private.
- [ ] Setup run twice with state identity verified.
- [ ] Environment parsed by allowlist, never sourced/evaled.
- [ ] Port configuration works end-to-end on default and alternate port.
- [ ] Health, stream, API and browser smoke pass from required sides.
- [ ] Requested shutdown and unexpected child death both tested.
- [ ] Final running/stopped state and rollback documented.

See `references/node-react-wsl-smoke.md` for a condensed worked verification matrix.
