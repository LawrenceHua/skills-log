---
name: disjoint-subagent-fanout-contract
description: Make parallel coding-agent fan-out safe beyond non-overlapping files by freezing shared interfaces, test hooks, and an acyclic lock order before dispatch, verifying canonical write-set disjointness on briefs and returned diffs, keeping cross-cutting files with one integrator, and running cross-helper lifecycle tests before closing findings.
---

# Disjoint subagent fan-out contract

Giving two parallel coding agents non-overlapping file lists prevents git merge conflicts, but it does **not** prevent broken shared types, inverted lock acquisition orders, mismatched test stubs, or mid-flight lifecycle races across modules. This contract defines what must be frozen before spawning parallel helpers, what each helper may touch, and what the single integrator must prove before any finding counts as closed.

## 1. Confirm fan-out eligibility first

Fan out parallel helpers **only** when the work splits cleanly into two or more canonically disjoint write sets with a stable boundary between them. If the task is tightly coupled inside one module or requires iterating on shared types, keep it with one writer instead of fabricating artificial splits.

## 2. Freeze and commit the shared contract before spawning

Before launching a single helper, commit one small base commit (`base_sha`) containing the shared coordination invariants so every helper builds against identical definitions:

1. **Shared interface commit (`interface_sha`):** Public types, function signatures, event payloads, error codes, and serialization schemas shared across helper boundaries.
2. **Test-hook signatures (`test_hook_hash`):** Deterministic seams, dependency-injection protocols, or clock/storage interfaces helpers will use for hermetic testing.
3. **Acyclic global lock order (`lock_order`):** Whenever helpers touch concurrent state, caches, queues, or transactions, write down the strict total order in which locks or resources may be acquired (for example `L1: session_lock -> L2: cache_lock -> L3: disk_lock`). No helper may acquire an earlier lock while holding a later one.

Never ask parallel helpers to "agree on the interface as they go" or invent their own lock ordering.

## 3. Enforce canonical disjoint write manifests

Assign every helper an explicit, non-overlapping write manifest and validate disjointness mechanically **before dispatch** and again **on every returned diff**:

- Normalize all paths cleanly (`realpath` / repo-relative POSIX paths).
- Check disjointness **case-insensitively** (critical on macOS/Windows filesystems where `Auth.swift` and `auth.swift` collide).
- Check **directory containment** (if Helper A owns `src/auth/`, Helper B cannot own `src/auth/token.ts`).
- Give every helper:
  - The exact same `base_sha`.
  - A unique writable git worktree or isolated clone.
  - Its exact allowed write list and explicit read-only references.
  - One concrete done-verification command it must run inside its worktree.
  - A scratch disk cap and clean archive destination for its patch and test output.

If a helper's returned diff touches even one file outside its manifest, reject the diff and re-scope rather than manually cherry-picking surprises.

## 4. Reserve cross-cutting files to a single integrator

Never split shared wiring files across parallel helpers. One designated **integrator** exclusively owns:

- Project and workspace manifests (`package.json`, `Cargo.toml`, `pyproject.toml`, `.xcodeproj/project.pbxproj`).
- Dependency lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `uv.lock`, `Cargo.lock`).
- Database migrations and schema version files.
- Shared test fixtures, mocks, and CI workflow files.
- Merging helper branches/patches into one combined integration SHA.

Helpers that need a new dependency, migration, or project-file entry declare the requirement in their handoff note instead of editing the shared file themselves.

## 5. Close findings only on integrated cross-helper proof

A syntax check (`tsc --noEmit`, `swiftc -parse`, `py_compile`) or an isolated per-helper unit test proves local compilation, **not** global correctness. The integrator closes findings only after:

1. Applying all verified helper patches onto one combined integration commit (`integrated_sha`) and verifying `git diff` matches the union of allowed manifests plus integrator-owned wiring.
2. Running the full build and unit suite on `integrated_sha`.
3. Running **cross-helper lifecycle transition tests** that exercise boundaries across helper modules — such as `logout`, `cancel`, `account-switch`, `timeout`, or `reconnect` occurring mid-flight while another helper's async operation is active — confirming no deadlock, stale state writeback, or lock-order violation.
4. Submitting the combined `integrated_sha` and full unified diff to an independent verifier (different from the helpers) before marking findings closed.
5. Archiving every helper's patch, logs, and reports (with SHA-256 checksums) before deleting temporary worktrees.

## Never

- Never spawn parallel coding helpers before committing shared interfaces, test-hook signatures, and an acyclic lock order.
- Never allow two helpers to overlap in write scope (including case-insensitive collisions or parent/child directory overlap).
- Never let parallel helpers edit lockfiles, project manifests, migrations, or shared fixtures concurrently.
- Never treat per-helper syntax checks or isolated unit passes as closure of cross-module or concurrency findings.
- Never delete helper worktrees before verifying their diffs and receipts are safely archived on disk.

## When to use

- Splitting a multi-module feature, refactor, or bug burn-down across two or more parallel subagents or git worktrees.
- Auditing why parallel coding agents produced clean merges that still deadlocked, broke types, or failed on mid-flight cancellation.
- Reviewing a multi-agent delegation brief before dispatching parallel writers.

## How to use

1. Copy the `disjoint-subagent-fanout-contract` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `disjoint-subagent-fanout-contract` skill by name.
3. Example prompts:
   - "Use the disjoint-subagent-fanout-contract skill to design a 3-worker parallel plan for this refactor: freeze the shared interface and lock order first, verify canonical write-set disjointness, and specify the integrator's cross-helper lifecycle tests."
   - "Audit these three subagent worktree diffs with disjoint-subagent-fanout-contract before integrating them into one commit."
