---
name: cross-platform-process-lifecycle-testing
description: Use when testing subprocess trees for leak-free teardown.
---

# Cross-Platform Process Lifecycle Testing

Use this skill when automated tests or smoke checks start long-lived process trees such as `npm` → `concurrently` → workspace scripts → Vite/tsx/tsc, local servers, watchers, or child CLIs.

## Goal

Prove both halves of lifecycle correctness:

1. the process tree becomes ready and behaves correctly;
2. teardown removes the entire tree and releases every resource it owned.

A passing readiness check is not sufficient if descendants, ports, temporary clones, listeners, or timers remain afterward.

## Workflow

1. **Create an isolated fixture**
   - Prefer a temporary clone/workspace.
   - Use explicit ports selected for this run.
   - Configure servers with strict-port behavior so a residue cannot be masked by automatic fallback to another port.

2. **Track ownership explicitly**
   - Retain the root child PID/process handle.
   - Associate temporary paths and ports with that root.
   - Never select processes for termination by a broad name such as `node`, `vite`, or `npm` alone.

3. **Start with platform-correct grouping**
   - POSIX: spawn detached when group signaling is required; signal the negative PID/process group.
   - Windows: retain the root PID and terminate its descendant tree with `taskkill /PID <pid> /T /F` during forced cleanup.
   - Coordination flags such as `concurrently --kill-others` are defense in depth, not a replacement for controller-owned tree teardown.

4. **Require readiness**
   - Probe each service over its real interface (HTTP/health endpoint, socket, or expected output).
   - Bound readiness with a timeout and include captured child output in failures.

5. **Put all acquired resources under `try/finally`**
   - Include temporary-directory creation, port allocation, spawn, and readiness in the protected scope.
   - Use optional handles so cleanup remains safe after partial setup.

6. **Terminate the tree, not only the wrapper**
   - First request graceful termination when supported.
   - Wait for `close`/`exit` with a bounded grace period.
   - Escalate to forced tree/group termination if needed.
   - Make cleanup idempotent so normal completion, assertion failure, and external cancellation use the same path.

7. **Verify negative postconditions**
   - Assert every selected port is no longer listening.
   - Assert no Node/npm/Vite process remains whose command line is associated with the temporary fixture.
   - Assert the temporary fixture was removed.
   - Do not infer cleanup merely because the wrapper emitted `exit`.

8. **Exercise failure cleanup**
   - Add fault injection after readiness and verify the `finally` path still clears ports, descendants, and temporary files.

## Safety Rules

- Never kill unrelated processes by executable name or port alone.
- Before forced termination, bind the target to the PID tree created by the test; command-line/path checks are an additional guard.
- Avoid fixed common development ports in automated smoke tests.
- Do not accept automatic port fallback in lifecycle tests.
- Do not report cross-platform verification for a branch that was only exercised on one OS; state which path ran and keep the other path covered statically or in CI.

## Review Checklist

- [ ] All resource acquisition is inside the cleanup scope.
- [ ] Explicit unique ports and strict-port mode are used.
- [ ] Readiness is bounded and checks the real service.
- [ ] Teardown targets only the spawned tree/group.
- [ ] The test waits for process closure.
- [ ] Ports are proven free afterward.
- [ ] Associated descendant processes are proven absent.
- [ ] Temporary fixtures are removed on success and failure.
- [ ] Fault-injection cleanup is covered.
- [ ] OS-specific evidence is reported honestly.

## Reference

See `references/dev-server-smoke-pattern.md` for a condensed implementation pattern and failure modes validated in a React/Vite/Node monorepo session.
