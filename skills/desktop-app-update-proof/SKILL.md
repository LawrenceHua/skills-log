---
name: desktop-app-update-proof
description: Prove a desktop app update really happened by checking updater status, version or commit change, signature and real screenshots instead of a new process ID.
---

# Desktop app update proof

A failed update can restart the old build, or leave it running, while a check that only looks for a new process ID reports success. Passing unit tests and an HTTP 200 from a backend say nothing about what the user sees.

## 1. Before updating

- Record installed version, source commit and build identifier.
- Make sure the backend the new build depends on is installed and healthy.
- Check that the version string uses the exact format your updater and tests parse. An extra segment can silently break a comparison.
- Test the checker itself: feed it a "failed" status and an unchanged version, and require a failure for both.

## 2. Require all four signals

1. The updater's own status file says succeeded **and** complete. Treat failed, error, aborted or refused as failures, and refuse a symlinked status file.
2. Version or commit actually changed from the recorded value.
3. The installed bundle passes signature verification (on macOS: `codesign --verify --deep --strict <app>`).
4. Before and after screenshots show the relaunched window working. Open and look at the images.

Missing any one means the update is not verified.

## 3. Look at every screen

Visit each tab or view and perform at least one real, harmless end-to-end action. Check for clipped content, raw markup, duplicate rows, stale entries, blank or black captures and noise in the user's view. Fix defects in the code or data producer that created them, never by editing a cached file.

## 4. Traps

- **Self-matching process search.** `pgrep -f <app path>` can match the shell command that contains that path, so an installer believes the app is still running. Use a bracketed pattern such as `[M]yApp` or call the installer directly.
- **Two UI drivers at once.** Run GUI automation one at a time.
- **Dirty or claimed worktrees.** If another session holds the files, report the fix as blocked and leave them alone.

## When to use

- Verifying an in-app update, "force update" button or installer script.
- An update reports success but the old behavior is still there.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `desktop-app-update-proof` skill by name.

Example prompts:
- "Use desktop-app-update-proof to verify that build N+1 is what is now running, and show each of the four signals."
- "Use desktop-app-update-proof to harden our update smoke test, which only checks the process ID."
