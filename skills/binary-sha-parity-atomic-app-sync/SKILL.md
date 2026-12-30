---
name: binary-sha-parity-atomic-app-sync
description: Keep compiled desktop apps and local backends at exact git-commit parity across multiple machines by embedding a clean-tree-only BUILD_GIT_SHA sentinel in the binary, building pre-commit bundles inside an ephemeral remote disk image before advancing main, fast-mirroring verified bundles, and deferring relaunch during active media playback.
---

# Binary SHA parity and atomic app sync

When you develop and dogfood a native desktop app (such as a Tauri, Rust, Swift, or Go-backed shell) alongside a local backend across two machines, four drift bugs show up repeatedly: the running app silently executes an older build than `HEAD`, build scripts stamp a commit SHA onto dirty uncommitted code, committing to `main` before a multi-minute compile leaves the UI showing "behind" during every update, or an auto-relauncher kills the app mid-session while audio or user work is active. This method closes all four gaps cleanly.

## 1. Embed a clean-tree-only `BUILD_GIT_SHA` sentinel in the binary

Do not rely on marketing version numbers, build timestamps, or mutable sidecar files to tell which code a compiled app is running.

1. **Refuse dirty-tree SHAs at build time:** in your build script (e.g. `build.rs` or linker flags), check `git status --porcelain --untracked-files=normal`. Embed `BUILD_GIT_SHA=<40-hex-HEAD>` **only** when output is completely empty (`0` lines); otherwise embed `BUILD_GIT_SHA=unknown`.
2. **Read the sentinel directly from the compiled binary:** measure live parity across your repo and installed app bundles on every host by grepping the binary bytes directly:
   ```sh
   git -C "<repo>" rev-parse HEAD
   git -C "<repo>" status --porcelain=v1 --untracked-files=normal   # must be empty
   LC_ALL=C grep -aoE 'BUILD_GIT_SHA=[0-9a-f]{40}' "<app-binary-path>" | head -n 1
   ```
3. **Classify parity into four explicit states:**
   - `synced`: primary binary SHA, secondary host binary SHA, and repo `HEAD` all match with `0` dirty lines.
   - `secondary_drift`: primary binary matches `HEAD`, but a secondary machine is missing the app or holds an older `BUILD_GIT_SHA`.
   - `behind`: repo `HEAD` moved ahead of the compiled binary.
   - `dirty_source`: repo holds uncommitted or untracked changes (never claim `synced`).

## 2. Eliminate "behind" lag with pre-commit remote builds in an ephemeral image

When heavy compilation runs on a dedicated build host (keeping your primary workstation cool and fast):

1. **Stage before advancing `main`:** instead of committing straight to `main` and waiting minutes while the UI flags `behind`, create a temporary commit object from your staged index using `git write-tree` + `git commit-tree`, pack a `git bundle`, and stream it to the build host.
2. **Compile inside a size-capped ephemeral disk image:** verify free disk headroom on the build host (e.g. `>= 8 GiB` free), mount a bounded sparse disk image or ephemeral container (for example a `3 GiB` sparse APFS image on macOS) with `trap cleanup EXIT INT TERM` so failed builds leave zero leftover artifacts, and run bundle-contract tests plus `--locked` release tests inside it.
3. **Validate before flipping `HEAD`:** verify the built bundle's application identifier (e.g. `CFBundleIdentifier`) and confirm its embedded `BUILD_GIT_SHA` equals the exact candidate commit SHA.
4. **Flip and install atomically:** only after the verified bundle is ready, advance `main` to the candidate SHA and install the validated bundle simultaneously across both hosts so the app jumps directly from synced `old_HEAD` to synced `new_HEAD`.

## 3. Fast-mirror verified binaries to drifted hosts without rebuilding

When the primary host already holds a verified bundle matching `HEAD` (or another agent currently holds a write lease on the repository) and only a secondary host is behind:

1. Support a `--sync-secondary-only` mode (with `--dry-run` preview) that copies the verified primary bundle over SSH/rsync with SHA-256 verification instead of recompiling.
2. Validate the bundle identifier and embedded `BUILD_GIT_SHA` inside a staging directory on the secondary host **before** swapping it into the install path.
3. Rotate the prior working bundle to a timestamped backup (`.prev-<UTC>`) and update any application-launcher or `~/bin` symlinks atomically.

## 4. Defer disruptive relaunches and make pauses and rollbacks one-step

1. **Guard active playback and foreground sessions:** before restarting a running desktop app PID, confirm the replacement bundle passed SHA and identifier validation, and check whether active audio playback (for example `afplay` or an unpaused audio element) is running. If active, log `SKIPPED_MEDIA_ACTIVE` and defer relaunch until idle unless the user explicitly passed `--force` or clicked a manual update button.
2. **Detach post-commit rebuild hooks cleanly:** if a `post-commit` hook spawns an automatic refresh, launch it in a detached session (`start_new_session=True`, zero `SIGHUP`) behind a PID lockfile, with an explicit opt-out env var (e.g. `SKIP_POST_COMMIT_AUTO=1`) for test commits and pre-commit staging flows.
3. **Pause without tearing down schedulers:** support a hold file (e.g. `~/.config/<app>/autoupdate.hold`) that makes scheduled update ticks log `held` and exit cleanly without unloading the scheduler job.
4. **Keep rollback mechanical:** to revert a bad native build, move `.prev` / `.prev-<UTC>` back into place, verify its embedded `BUILD_GIT_SHA` via `grep -aoE`, and relaunch onto the restored binary.

## Never

- Never stamp a git commit SHA into a compiled binary when `git status --porcelain` is non-empty.
- Never advance `main` and walk away before a required remote native build completes and reaches `synced` parity.
- Never kill a running desktop app PID before validating the staged replacement bundle's identifier and `40-hex` `BUILD_GIT_SHA`.
- Never terminate an app during active audio/media playback without an explicit user-triggered `--force`.
- Never run heavy native toolchains on a constrained primary host when a dedicated build host is designated for compilation.

## When to use

- Building and syncing a locally installed desktop app (Tauri, Rust, Swift, Electron) and its local backend across two machines.
- Fixing stale "N updates behind" UI banners, dirty-tree build stamps, or drifted secondary-machine installs.
- Hardening an auto-updater script with pre-swap bundle validation, rollback backups, and active-media relaunch deferral.

## How to use

1. Copy the `binary-sha-parity-atomic-app-sync` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `binary-sha-parity-atomic-app-sync` skill by name.
3. Example prompts:
   - "Use the binary-sha-parity-atomic-app-sync skill to add a clean-tree-only `BUILD_GIT_SHA` sentinel to our Tauri app, plus a parity check command that distinguishes `synced`, `secondary_drift`, `behind`, and `dirty_source`."
   - "Refactor our desktop app update script with binary-sha-parity-atomic-app-sync so it builds from a pre-commit `git bundle` on our build host, keeps `.prev-<UTC>` backups, and defers relaunch while audio is playing."
