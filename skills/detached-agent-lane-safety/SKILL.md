---
name: detached-agent-lane-safety
description: Prevent silent failures when launching detached or headless multi-agent lanes by isolating process groups, checking sign-in expiry, bounding approvals, separating worktrees, and enforcing non-interactive flags.
---

# Detached Agent Lane Safety

Headless and detached agent lanes fail from runtime and operating-system traps before model quality matters. Apply these fences before dispatching parallel work and when diagnosing stalled, empty, or killed runs.

## When to use

- Before launching parallel headless or detached agent lanes.
- When lanes exit zero without edits, hang silently, or kill siblings.
- When a worktree cannot commit or write lock files.
- After a mass idle period or a fleet of empty outputs.

## Process

1. Check live lane health before dispatch: authentication validity, quota per model family, binary capability, and current worktree state. Do not rely on binary presence alone.
2. Isolate each detached lane in its own session or process group. A timeout or group kill in one shell call must not terminate sibling lanes.
3. For linked worktrees, grant write access to the shared repository metadata and the state directory. Derive the common directory live rather than hardcoding a path.
4. Make non-interactive runs explicit: disable unneeded browser or external server integrations, ignore personal configuration where appropriate, and state that the lane must not delegate to another agent.
5. Prohibit background tasks and destructive commands in unattended briefs. If blocked on approval or a fence, stop cleanly and report blocked or take a read-only path.
6. On resume after mass idle or empty runs, inspect lane stderr logs for expired login or authentication failures before retrying anything.
7. Use a non-repository working directory for read-only judges that should not trigger repository hooks. Use absolute file paths.
8. Do not judge a redirected output file empty while its process is still alive; wait for exit because stdout may be buffered.
9. Align outer timeouts with known internal defaults. Do not replace hash-pinned executables without finding every caller that pins the hash.
10. Keep critical instruction files small and load only the needed references; auto-loaded context can be truncated past a size limit.

## Traps

- Multiple detached lanes launched in one shell invocation share a process group unless isolated.
- An expired sign-in can silently stop every headless lane in a fleet at once.
- A subagent waiting on an approval prompt or background task can hang for hours.
- A linked worktree may be writable for source files but not for shared repository metadata or lock state.
- A headless browser integration can leave orphaned browser processes and duplicate disk space.
- A quota cap for one model family is not proof that all families are down.
- A lane may read a global instruction and delegate to another agent unless told it is the executor.
- A verifier run from a leased repository directory may trigger write hooks even for read-only work.

## Verification

- Each lane has an isolated session or process group.
- Pre-dispatch probes show live authentication and capability.
- Unattended briefs contain no-background, no-destructive-command, and direct-execution clauses.
- Logs are scanned for expiry before retries.
