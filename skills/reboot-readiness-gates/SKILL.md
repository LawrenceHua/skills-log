---
name: reboot-readiness-gates
description: Before restarting a workstation, prove no unpushed work lives in temp folders and nothing blocks shutdown; after boot, refuse to report healthy until disk checks finish, external volumes are truly mounted and services answer.
---

# Reboot readiness gates

Restarting a development machine fails in quiet ways. Temp folders are purged at boot. Scripts that wait in the foreground can veto shutdown. External volumes mount late, often after a filesystem check that can take many minutes, and background jobs start before the mount completes. An early health report then says "green" while paths dangle. Treat a reboot as two gates: one before, one after.

## Gate 1: pre-reboot (read-only, fail closed)

Return `REFUSE` with the reason if any check fails; return `GO` only when all pass.

1. **Volatile git work.** Scan the system temp directories (shallow, depth 2) for `.git` directories and worktrees. For each, refuse if `git status --porcelain` is non-empty or if commits exist that no remote has (`git rev-list --branches --not --remotes`, and a detached `HEAD` check). Fix by pushing, moving the work to durable storage, or saving a verified bundle:
   ```sh
   git -C <repo> bundle create ~/<durable-dir>/<name>.bundle --all
   git -C <repo> bundle verify ~/<durable-dir>/<name>.bundle
   ```
2. **Shutdown vetoes and wake-ups.** Inspect any restart helper script you intend to use. Refuse if it runs a long foreground `sleep` (30 seconds or more), because a busy child shell makes the terminal app block shutdown. Detach the trigger and exit cleanly instead. Also refuse if stale "resume on login" flag files exist for loops you have paused; they wake a retired agent at login and burn quota.
3. **Active long writers.** Refuse while a bulk copy or sync, a build, or a deploy is writing (`rclone`, `rsync`, `xcodebuild` and similar). Interrupting them mid-write is how archives and checkouts get corrupted.
4. **Unattended boot survival.** If nobody will be at the machine, check disk encryption and auto-login state. With full-disk encryption on, a plain restart stops at the unlock screen; use an authenticated restart or warn the owner. Report an unset auto-login as a warning.

## Gate 2: post-reboot (never declare green early)

Do not write `VERIFIED` until this gate exits `0`.

1. **Filesystem checks still running.** Look for running disk-check processes (`fsck_apfs`, `fsck_hfs`, or the platform equivalent). While any exist, the verdict is `WAITING_REMOUNT` with a distinct exit code, never green. Re-run until it clears.
2. **Mounts are real.** For each required external volume, test with a real mount check (`os.path.ismount()` or `mount | grep`), not "the path exists": an empty stub directory looks identical to a missing disk. Then confirm each symlink into the volume resolves and a known file reads back.
3. **Resources recovered.** Record free space on the data volume, swap usage and the memory footprint of any daemon known to leak, so "reboot fixed the slowdown" is a measured claim.
4. **Core services answer.** Probe each local service's health endpoint with a short timeout (2 seconds) and quote the status codes. Read nested fields as well as the top-level status.
5. **Re-probe, don't carry over.** Anything you noted before the reboot (simulator runtimes, "service X was down") must be re-read live now.

### Exit codes

| Mode | `0` | `2` | `3` |
|---|---|---|---|
| pre-reboot | GO: safe to restart | REFUSE: blocker active | n/a |
| post-reboot | GO: mounts and services live | REFUSE: missing mount, broken link or dead service | WAITING_REMOUNT: disk check still running |

Ship a hermetic self-test that includes a failing arm for each refusal (an unpushed repo in a fake temp directory, an empty stub directory posing as a mount, a fake running disk check).

## Never

- Never leave the only copy of commits in a temp directory across a reboot.
- Never report post-reboot health while a disk check runs or a required volume is not truly mounted.
- Never test a mount with a plain "exists" check.
- Never put a long foreground sleep in a restart script.
- Never leave resume-on-login flags behind for paused loops.

## When to use

- You or the owner is about to restart a development machine, especially one with external volumes, agent loops or worktrees in temp folders.
- You are editing a restart helper script.
- You are asked "is everything back after the reboot?"

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `reboot-readiness-gates` skill by name.

Example prompts:

- "Use reboot-readiness-gates before I restart: check temp folders for unpushed commits and tell me what blocks shutdown."
- "Use reboot-readiness-gates to verify the machine after boot; don't call it healthy until the disk check ends and the external volume is truly mounted."
