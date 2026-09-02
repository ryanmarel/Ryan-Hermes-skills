---
name: artifact-promotion-gate-auditing
description: Use when reviewing FD-bound artifact promotion gates.
version: 1.0.0
metadata:
  hermes:
    tags: [artifact-promotion, fd-binding, snapshots, toctou, atomic-publication, security-review]
---

# Artifact Promotion Gate Auditing

Use this skill for security and correctness reviews of scripts that validate immutable artifacts, run auditors/comparators against snapshots, and atomically publish promotion or attestation records. It applies to firmware, release bundles, reproducible-build evidence, and other filesystem-backed promotion gates.

## Core review model

A sound gate must bind one coherent evidence state across four boundaries:

1. **Caller-visible inputs** — roots, selected files, checksum targets, expected configs, and tools.
2. **Consumer inputs** — the exact bytes and trees actually seen by auditors/comparators.
3. **Semantic result** — the comparator verdict must be associated with those exact snapshots, not merely schema-valid.
4. **Published record** — the final atomic record must bind the validated state without overwrite or parent rebinding.

Never infer end-to-end binding from a before/after inventory alone. A consume-and-restore race can leave endpoints unchanged.

## Review procedure

### 1. Establish the threat and trust boundaries

- Identify which paths are caller-controlled, user-writable, same-UID writable, or root-controlled.
- Decide explicitly whether a **malicious process already running as the same Unix UID** is in scope before designing tests or assigning severity. Do not silently expand an ordinary concurrent-race model into an in-process/`ptrace` adversary halfway through review.
- If malicious same-UID substitution is in scope, verify a real isolation primitive exists: separate UID, usable user/mount namespace, privileged sandbox, or an entirely anonymous/in-memory design. Mode bits, random names, retained FDs, and repeated `stat()` checks do not isolate against the owner.
- Recognize kernel API limits: Linux has no general atomic `mkdir-and-return-FD` primitive and no conditional `unlink-by-inode/FD`. Therefore `mkdir`→`open` and `stat`→`unlinkat/rmdir` cannot be made absolutely same-UID-safe by adding more pathname checks.
- When required isolation is unavailable, stop the hardening loop and make the trade-off explicit: provision isolation, redesign to anonymous/in-memory objects, retain evidence without destructive cleanup, or document same-UID malicious code as out of scope. Reviews must assess blockers against the agreed scope while listing residual risks honestly.
- Treat mode `0400` as mutable by the owner; it is not an immutability mechanism.
- Treat random names under a listable temporary parent as discoverable to the same UID.
- Distinguish a trusted root-owned interpreter from a user-writable wrapper/core/tool path.

### 2. Trace exact bytes through execution

For every manifest, profile, CONTROL/metadata file, expected config, checksum list and target, tool, renderer, and compared tree:

- record how it is opened (`O_NOFOLLOW`, parent FD, link count, type);
- record what bytes/metadata are captured;
- record what object the child process actually consumes;
- record what is revalidated and when;
- flag any pathname reopen that is not tied to the retained identity.

Private copies must either be passed through stable retained descriptors/sealed objects or receive complete binding checks around every consumer. Revalidating only source files does not prove what a child consumed.

### 3. Verify snapshot equivalence

- Preserve file bytes, file modes, directory modes, symlink target bytes, and any required hardlink topology.
- Account for process umask: `mkdir(source_mode)` is masked; use `fchmod` after opening the destination directory.
- Compare a normalized source inventory to the completed snapshot before running gates.
- Include a regression where SAFE and candidate differ only by one nested directory mode.

### 4. Review checksum semantics

- Parse checksum files byte-exactly with a documented format.
- Reject traversal, duplicate targets, malformed digest separators, unsupported escaping, and unwanted CR/CRLF.
- Do not use `splitlines()` when LF-only semantics matter unless `\r` is rejected first.
- Hash stable no-follow FDs and bind every target through final publication.

### 5. Validate semantic output, not only JSON shape

- Reject duplicate keys and non-standard constants.
- Require exact scalar types (`type(value) is int`) so booleans cannot satisfy integer comparisons.
- Recompute counts and canonical inventory digests from the exact compared snapshots.
- Compare every reported side to independently derived expected values.
- Run at least one end-to-end success fixture with the real auditor, comparator, and renderer; mocks alone may fabricate self-consistent PASS data.

### 6. Audit process lifecycle

- Use owned sessions/process groups, but inspect PGID/PID reuse windows.
- Do not reap a group leader and then assume the numeric PGID still identifies the same group.
- When PID-reuse safety is required, acquire every leader/descendant pidfd between matching `/proc/<pid>/stat` starttime reads. Treat unsupported pidfds, `EMFILE`, `ENFILE`, and signal-capability failure as fail-closed; run a self-pidfd/signal-0 preflight before launching each gate.
- Preflight is not sufficient by itself: reserve or structure enough identity resources that `EMFILE`/`ENFILE` after launch cannot abort TERM→KILL→reap. Test exhaustion while binding the leader and recursively discovered/escaped descendants; teardown must still reap every safely identified process and close retained pidfds.
- Signal descendants only through retained pidfds. If the Python API is unavailable but the kernel syscall is supported, a narrowly scoped `pidfd_send_signal` syscall wrapper is acceptable; never fall back to numeric check-then-`kill`. Do not assume a raw syscall number is architecture-independent (for example, MIPS ABIs apply syscall-number bases); use a libc/language API or a verified architecture/ABI mapping, and fail before launch on unsupported hosts.
- Do not put a blocking `waitid(..., WEXITED | WNOWAIT)` between TERM and the escalation deadline: a TERM-ignoring leader prevents KILL forever. Poll with `WNOHANG`, preserve the waitable leader identity, and enforce bounded gate runtime, TERM, KILL, and reap deadlines.
- If claiming descendant reaping, use stable process identities plus subreaper/waitpid semantics where appropriate. Recursively bind descendants from one process-table snapshot and also detect newly adopted non-baseline children.
- Detect and terminate descendants that escape the original PGID/session; `killpg()` plus a wait-only adopted-child loop can leave a `setsid()` child alive.
- Signal handlers should only set a deferred flag/counter. The run loop observes it and enters one uninterrupted TERM→KILL→reap sequence; repeated TERM/INT must not raise through or restart teardown.
- Test TERM/KILL escalation with a TERM-ignoring leader, escaped descendant chains, repeated signals, zombies, and deterministic identity reuse. In assertions, compare `(pid,starttime)` rather than requiring `kill(pid, 0)` to fail, because a busy host may legitimately reuse the PID.

### 7. Prefer evidence retention over destructive cleanup

- First ask whether cleanup is required at all. For forensic promotion evidence, require a caller-supplied absent directory outside every protected artifact/rootfs/output, create it no-clobber at mode `0700`, FD/path-bind it, and intentionally preserve it after success, failure, and signals.
- Audit the `mkdir`→`open` creation gap itself. A no-clobber `mkdir` does not prove the separately opened basename is the inode just created; a same-UID actor can rename the new directory away and substitute a foreign owner/mode-compatible directory. On Linux, a robust pattern is a 256-bit random sibling staging directory created/opened through the bound parent FD, followed by `renameat2(RENAME_NOREPLACE)` into the explicit caller path while retaining the staging FD and comparing installed/held inode identity. Apply equivalent binding to writable child directories. Add a synchronized post-install substitution test showing the foreign tree remains byte-identical and the genuinely created moved inode is retained.
- A retained evidence design should contain no recursive unlink/rmdir/rename/rmtree path. Closing descriptors is teardown; deleting evidence is not.
- Seal the completed top-level evidence directory metadata before launching gates when rename-away-and-back attacks must be detected, while separately rebinding each captured subtree/file.
- Reject a pre-existing evidence path without changing any byte or metadata and prove no gate child launched. Also test protected-root aliases, success retention, gate-failure retention, and signal retention.
- If a different class of temporary data truly must be removed, treat cleanup as a destructive security boundary: never rely on `stat()` followed by `unlinkat()`/`rmdir()`. Atomically quarantine only invocation-owned identities, verify the moved inode, and prove foreign files/trees survive synchronized final-removal swaps.

### 8. Audit wrapper and publication handoffs

- A `-f`/`! -L` check followed by pathname `exec` is still check→exec TOCTOU; bind the checked core object through execution.
- Explicitly document and verify interpreter trust anchors.
- For publication, prefer same-directory `O_TMPFILE`, exact mode/owner/link-count checks, write plus inode `fsync`, `linkat(AT_EMPTY_PATH)`, no-overwrite behavior, parent rebinding/ancestry checks, and parent `fsync`.
- Define the commit point before coding. A practical local-filesystem model is: the anonymous record inode is fully written and fsynced first; successful `linkat` is the atomic **logical visibility commit** and must mark lifecycle state immediately; parent-directory `fsync` then strengthens crash durability. Never leave a visible linked record while reporting an ordinary uncommitted failure because a later directory `fsync` raised. If durable-commit semantics rather than logical-visibility semantics are required, model the post-link fsync outcome explicitly as committed-but-durability-uncertain—rollback by pathname is not safe.
- Revalidate the complete evidence state at the last possible boundary before linking. This includes the caller-visible evidence root/parent path and every retained evidence subtree/file/result binding—not only original artifacts and tools. Add a synchronized final-boundary evidence-root and evidence-parent rename/replacement test; publication must not succeed when the designated evidence path no longer names the validated tree.
- Treat signal handling and publication as one commit protocol. A deferred flag check before `publish()` plus another before success output is insufficient: a signal can arrive between the check and `linkat`, yielding a record plus failure exit. Define one atomic commit point so pre-commit signals block the record and post-commit signals do not retroactively turn a committed record into failure; test signals immediately before and during the link boundary.

### 9. Enforce total generic failures

- Enumerate exceptions from traversal, copying, parsing, signals, cleanup, and publication.
- Prefer iterative FD-stack walkers over recursive implementations for attacker-controlled depth.
- Assert empty stdout plus one exact generic stderr line for deep trees and all controlled failures.

## Verification expectations

Run and report fresh evidence for:

- canonical fixture suite;
- syntax/compile and diff checks;
- directory-mode preservation;
- private snapshot/root replacement;
- fabricated comparator counts/digest and bool-as-int mutants;
- CRLF/lone-CR checksum cases;
- deep-tree generic-error behavior;
- cleanup child swaps;
- process identity/reaping;
- one real-tool end-to-end fixture.

Verification evidence is valid only for the exact final source. After any last-minute refactor—even moving syscall setup across a signal-mask boundary—rerun at least the focused regression, syntax/compile checks, and diff checks before claiming completion or committing. Do not report an earlier green run as proof for a later edit.

Do not touch real artifacts merely to review the gate. Promotion is blocked whenever any Critical or Important finding can cause false attestation, foreign-data deletion, unrelated-process signaling, or failure-contract leakage.

## Detailed references

- See `references/fd-bound-promotion-gate-review.md` for condensed failure patterns and deterministic probes from a hardened firmware-promotion review.
- See `references/retained-evidence-pidfd-lifecycle.md` for caller-owned forensic evidence, zero destructive cleanup, pidfd pre/post starttime binding, deferred signals, recursive descendants, and PID-reuse-safe tests.
- See `references/same-uid-threat-and-commit-boundaries.md` for feasibility limits of same-UID filesystem defense, explicit threat scoping, retained-evidence trade-offs, and coherent `linkat`/directory-fsync commit semantics.
- See `references/scope-aware-commit-review.md` for deterministic logical-commit tests, live validation of an amended isolation boundary, accepted-limitation handling, and the final approval-report shape.
