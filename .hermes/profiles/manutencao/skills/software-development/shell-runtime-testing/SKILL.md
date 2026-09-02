---
name: shell-runtime-testing
description: Use when testing shell CLIs, daemons, locks, signals...
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [shell, testing, cli, daemon, signals, mutation-testing]
    related_skills: [test-driven-development, systematic-debugging]
---

# Shell Runtime Testing

## Purpose

Build dynamic, behavior-level tests for shell controllers and daemons whose contracts involve filesystem state, locks, long-running loops, signals, dry-run modes, and persistent state machines. Prefer real process and filesystem behavior over source inspection or mocked function calls.

## Trigger

Use this skill when reviewing or extending tests for:

- POSIX/Bourne shell CLIs;
- hotplug/event hooks whose dispatch must be exclusive;
- one-shot and loop modes;
- atomic directory locks;
- `TERM`/`INT` cleanup traps;
- sysfs-like or file-backed output;
- dry-run/no-write guarantees;
- debounce or persisted candidate/stable state;
- review findings where production appears correct but dynamic coverage is missing.

## Workflow

### 1. Translate each finding into an observable contract

For every review finding, write down:

- process entry mode and fixtures;
- readiness signal;
- external stimulus;
- final filesystem/output/process state;
- one deliberate regression that the assertion must detect.

Do not accept “conforms by inspection” when the review asks for dynamic evidence.

### 2. Build isolated fixtures

Use a fresh temporary root for each process-level case. Redirect production roots through environment variables rather than adding test-only branches to production logic. Fake external commands with executable fixture scripts on a temporary `PATH`, but exercise the real controller process.

Each case must own its runtime directory. Never reuse a stale lock, stable state, or candidate file across signal tests.

### 3. Wait for observable readiness

Never use a blind fixed sleep as proof that a daemon entered its loop. Poll for bounded, externally visible evidence such as:

- lock directory exists; and
- first reconciliation wrote a stable-state file or expected output.

On timeout, terminate and reap the child before failing the test.

When the process under test can spawn descendants, the fixture must own a process group/session rather than only a direct child PID. After termination, verify the entire owned group is gone; inspect the process table using a unique fixture marker so an orphaned helper or `sleep` cannot hide behind a passing parent-status assertion.

### 4. Test signals as real process events

Start the actual loop, wait for readiness, send each required signal separately, and `wait` for process termination. Assert:

- required final outputs for every controlled channel;
- trigger mode and value, not only brightness;
- lock removal;
- successful/expected exit status;
- no orphaned process.

Background shells may inherit ignored `SIGINT`. On GNU/Linux test hosts, launch through `env --default-signal=INT` (or the signal under test) so the child can install and receive its trap. Treat this as a harness detail, not production behavior.

### 5. Cover state machines as transitions, not snapshots

For debounce and persisted state, test:

- both filtered directions;
- first and threshold samples;
- return to stable state before threshold;
- candidate/count cleanup;
- every immediate interrupting state while a candidate is pending;
- recovery after an immediate state.

Assert persisted files as well as rendered output.

### 6. Prove dry-run means no mutation

Snapshot both output roots and runtime roots before and after. Include paths, file type, permissions, size, timestamps, and content where practical. Seed sentinel, stable, candidate, and count files so a regression cannot hide behind an empty runtime directory. Assert explicitly that no lock appears.

### 7. Validate test sensitivity with temporary mutants

When production already implements the behavior and the new test passes immediately, do not invent or persist a production defect merely to force RED. Instead:

1. establish a green baseline;
2. run the new assertion against real production;
3. create an ephemeral copy of the system under test;
4. introduce one controlled regression per finding;
5. require non-zero exit **and the expected assertion message**;
6. delete the mutant;
7. rerun the canonical suite.

Call this mutation/sensitivity validation, not strict feature TDD.

A narrow controller-path environment override in the test harness is acceptable when its default remains the canonical production path.

### 8. Respect one-shot real-execution gates

When a task permits an expensive or side-effecting orchestrator to run only once, treat that invocation budget as part of the test contract:

1. finish every prescribed focused, syntax, and source-check gate first;
2. capture the orchestrator's combined output and exact exit status on its first real invocation;
3. if it fails, do not retry, patch, or bypass it unless the user explicitly authorizes a new attempt;
4. preserve failure evidence, then inspect only non-mutating postconditions (artifact/worktree presence, cleanup completion, canonical source state, and tracked Git state);
5. mark all artifact-dependent checks as blocked rather than substituting source-level evidence for image-level proof.

A cleanup trap that removes partial work is useful evidence, but it does not turn a failed build into a successful audit. Report absent artifacts and skipped checksum/extraction steps explicitly. See `references/one-shot-build-gates.md` for a concrete reporting pattern and an OpenWrt make-context diagnostic.

### 9. Verify and commit within scope

Run, fresh and in the task-prescribed order:

- shell syntax checks for production and tests;
- the complete scoped suite;
- diff whitespace/hygiene checks;
- repository status and commit inspection.

Task-specific verification commands outrank generic suggestions when a broader command would violate an explicit no-build or no-network boundary. Report skipped commands with the exact scope reason; do not silently substitute them.

When a later verification request names a potentially mutating target such as `make check`, first inspect its dependency graph and preferably the build tool's dry-run mode (for GNU Make, `make -n check`). Read the planned prerequisites and filesystem mutations. If it resolves only to check/lint stamps rather than compile/install/image targets, run the literal command when explicitly requested and report its exit code. Treat warning text separately from status: nonfatal missing-optional-dependency or mirror-hash warnings do not make an exit-0 check fail, but preserve them in the result summary. If the dry run crosses an explicit no-build/no-mutation boundary, do not run the real target: preserve the boundary, report the concrete commands or paths that make it out of scope, and rerun the task-prescribed focused suite. Do not describe this as a tool failure—the target is intentionally withheld by scope.

For build orchestrators tested without real compilation, use a temporary fake workspace and a mock `PATH` that records process events, injects per-variant failures, and creates minimal fake artifacts. Assert event ordering and final filesystem state, not merely command presence. See `references/isolated-build-orchestrator-harness.md`.

When the contract protects filesystem universes or publishes staged artifacts, treat scanners and rename semantics as security boundaries: explicit fail-on-error traversal, byte-safe paths, descriptor hashing with pre/post `fstat`, exclusive owned staging, dangling-symlink collision checks, and kernel-enforced no-replace publication. Baseline protected evidence before snapshot/copy work, and retain every pre-existing negative gate when changing architecture. See `references/fail-closed-filesystem-orchestrators.md`.

For Python comparators and report publishers, bind every validated input to parent-FD/name/inode/exact bytes, validate only private snapshots, and rebind all inputs immediately before publication. On Linux filesystems that support it, prefer same-directory anonymous `O_TMPFILE` staging and bind that exact retained FD to an absent final basename with `linkat(AT_EMPTY_PATH)`; this eliminates the named-source swap and cleanup race entirely. Treat `stat(name)` followed by `replace`/`unlink` as a remaining TOCTOU—not proof of owned-inode consumption. Require final-`linkat` collision tests, output/input/root disjointness checks, and synchronized real `SIGTERM` cleanup tests in addition to ordinary collision/replacement and generic dependency-error boundaries. See `references/secure-atomic-python-publication.md`.

When same-UID replacement is in scope, ordinary mode-0400 snapshots plus pre/post checks are not immutable. Execute tools and expose inputs through retained inherited descriptors, preserve directory modes with post-`mkdir` `fchmod`, derive comparator counts/digests/semantic differences independently, and pin process-group identity with `waitid(..., WNOWAIT)` before any `killpg`. Be careful with procfs descriptor paths: a bare `/proc/self/fd/N` is itself a symlink and correctly fails final-component `O_NOFOLLOW`; use `/proc/self/fd/<parent-fd>/<child>` or explicitly `dup` a validated parent-FD protocol. See `references/fd-bound-python-gates.md`.

If a requested report is ignored by Git, update it as requested but do not force-add it unless the user explicitly asks. Commit only tracked/in-scope corrections and disclose that the report remains ignored.

## Quality Gates

- Every finding maps to at least one direct assertion.
- Every new assertion is shown sensitive by prior RED or controlled mutation.
- Signal tests reap the entire owned process group/session on success and failure, then verify no fixture-marked descendant remains.
- No test relies only on blind sleeps.
- Dry-run tests cover runtime state, not merely visible output.
- State-machine tests cover both directions and interrupting states.
- Final verification is fresh and has exit code 0.
- Security-sensitive enumerators propagate producer/traversal status; process substitution does not silently discard it.
- Remediation reviews map every original finding to resolved/partial/unresolved evidence rather than inferring integral closure from a green suite.
- One-shot invocation budgets are consumed at most once; failed runs preserve evidence and block artifact-dependent claims.
- Preexisting untracked artifacts remain untouched.
- Atomic publishers prove both pre-creation collision safety and post-check pathname-swap safety; `stat`-then-`replace`/`unlink` is not accepted as atomic ownership proof.
- Quarantine cleanup is tested at the final `unlink`/`rmdir` syscall, not only before rename or directory open; random names do not bind destruction against a same-UID swapper.
- Descendant signalling uses post-acquisition-validated pidfds and fails closed when stable identity is unavailable; numeric check-then-`kill` fallback is forbidden under PID-reuse safety requirements.
- Repeated signals cannot interrupt bounded TERM/KILL/reap or filesystem teardown, and cleanup failure cannot be swallowed into a success result.
- Output and staging paths are disjoint from validated inputs and protected roots, including lexical and symlinked-parent aliases.
- Fixed-name staging has a synchronized real-`SIGTERM` cleanup test or an explicit externally managed recovery protocol.

## Pitfalls

- A swapped secondary output can overwrite the primary output and make a test fail earlier than intended; mutate channels within the same pair to verify the direct mapping assertion.
- A child started in an asynchronous shell list may ignore `SIGINT`; reset the signal disposition in the harness before `exec`.
- Checking only lock creation does not prove the first loop iteration ran; wait for lock plus reconciliation evidence.
- Comparing only file content can miss metadata mutation; include metadata when the contract is “no writes.”
- A generic mutant crash proves little; require the expected failure label.
- Broad event needles can produce false ordering evidence (for example, fixture `cp` calls preceding the actual artifact publication). Assert exact command vectors and unambiguous completion markers such as atomic rename events.
- A single `EXIT INT TERM` trap that preserves `$?` may turn a direct signal into success; map signals to explicit nonzero exits and centralize cleanup in EXIT.
- Bash may defer INT/TERM traps while synchronously waiting on an external command. For controlled gate shutdown, launch the gate in an owned process group/session, retain the leader PID, `wait` explicitly, and have the signal trap terminate and reap the full group before exiting nonzero. Killing only a direct shell child can orphan grandchildren. In the harness, `$!` for a backgrounded shell function can identify a wrapper subshell rather than the real controller; signal the real process identified by readiness evidence, reap the wrapper too, and verify no fixture-marked process remains.
- Do not force an ignored task report into Git without explicit authorization.

## References

- `references/dual-channel-shell-controller-review.md` — concrete fixture and mutation patterns distilled from a dual-channel LED controller review.
- `references/hotplug-dispatch-exclusivity.md` — dynamic fake-controller harness for proving allowed-only shell hook dispatch, including background-call polling and mutation sensitivity.
- `references/one-shot-build-gates.md` — fail-closed handling, evidence capture, and reporting for a single permitted real build invocation.
- `references/fail-closed-filesystem-orchestrators.md` — byte-safe scanners, descriptor hashing, early baselines, owned staging, no-clobber publication, exact-vector mocks, and retained gate matrices.
- `references/secure-atomic-python-publication.md` — parent-FD input/root/output binding, Linux `O_TMPFILE` + `linkat(AT_EMPTY_PATH)` no-replace publication, disjointness, synchronized signal cleanup, deterministic final-collision tests, and generic helper error boundaries.
- `references/immutable-evidence-promotion-gates.md` — FD/byte-bound non-mutating promotion from validation through atomic publication, including command binding, semantic gate-output validation, exact schema/vector mutants, output-parent rebinding, and process-group cleanup.
- `references/fd-bound-python-gates.md` — inherited-FD consumer paths, mode-exact snapshots, independent comparator authority, tracked-identity cleanup, subreaper/WNOWAIT lifecycle, and wrapper core/interpreter binding.
