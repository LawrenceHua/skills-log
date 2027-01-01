---
name: multi-cli-lane-runtime-traps
description: Avoid recurring process-group, worktree-permission, auth-expiry, approval-hang, and flag traps when launching detached multi-CLI or headless agent lanes.
---

# Multi-CLI Lane Runtime Traps

Detached multi-CLI orchestration usually fails from OS and runtime traps rather than model errors: silent zero-output exits, sibling-lane kills, worktree permission failures, expired sign-ins, approval hangs, and unsafe default flags.

## When to use

- Before launching detached, headless, or parallel agent lanes.
- Before using linked version-control worktrees for write-capable agents.
- When diagnosing stalled, empty-output, or mass-idle multi-agent runs.
- When a lane returns success without editing files or hangs waiting for approval.

## How to use

1. **Check live runtime receipts first.** Confirm authentication, available models, and required flags from a live call or status command. Do not assume a binary exists or that a quota reset happened because the last known state said so.
2. **Verify linked-worktree permissions.** If a write-capable lane runs in a linked worktree, ensure both the shared repository metadata directory and the state directory are writable. Derive the shared directory live instead of hardcoding it.
3. **Isolate every detached lane into its own session or process group.** Never launch several detached lanes in one shared shell process group; a timeout or group kill can terminate unrelated siblings.
4. **Disable unnecessary startup tools for unattended runs.** Headless lanes should not spawn browser automation, desktop integrations, or tool servers they do not need. Use strict empty tool configs where non-tool work is intended.
5. **Prevent self-delegation.** Every implementation brief must state that the assigned agent is the executor and must implement directly rather than re-delegate the work.
6. **Remove interactive and background traps from the brief.** State: no background tasks, no destructive commands, and if blocked on approval or a fence, stop cleanly and report blocked or take a permitted read-only path.
7. **Sweep for expired sign-ins before mass retries.** After mass idle or empty runs, search lane logs for login-expired and authentication failures first. A single expired credential can silently stop many headless agents.
8. **Account for CLI-specific behavior.** Prompt-mode flags may reject autonomy switches, buffered stdout may look empty while a process is alive, internal timeouts may clash with outer wrappers, and instruction files may be truncated beyond a size budget.
9. **Check pinned binaries and wrappers.** Before replacing a hash-pinned executable, find every caller that validates its digest and update the pin intentionally.
10. **Probe before dispatch.** Record common-directory path, writable state path, live auth receipts, and session isolation method in the launch notes.

## Never

- Never launch multiple detached lanes in one shared process group without session isolation.
- Never run a write-capable lane in a linked worktree without writable shared metadata and state paths.
- Never omit the no-self-delegation, no-background-tasks, and no-destructive-command clauses from unattended briefs.
- Never declare a buffered output file empty while its process is still alive.
- Never replace a hash-pinned executable before locating every importer of its pin.
- Never retry a mass-idle wave before checking logs for expired sign-ins.
