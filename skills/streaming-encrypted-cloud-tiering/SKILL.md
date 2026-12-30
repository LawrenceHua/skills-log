---
name: streaming-encrypted-cloud-tiering
description: Keep low-headroom machines out of disk danger by reclaiming allowlisted regenerable caches first, streaming snapshot-screened cold directories straight to encrypted cloud storage with zero local staging bloat, promoting .partial uploads atomically with manifest sidecars, and hydrating verified copies on demand.
---

# Streaming encrypted cloud tiering

When a primary machine is already short on disk space, running `tar` or `zip` locally before uploading to cold cloud storage can exhaust the remaining gigabytes and crash active workloads. Copying live directories without a snapshot risks mid-upload drift or leaking restricted files buried inside nested archives. This methodology pairs a three-tier storage ladder with zero-local-staging streaming offload, crash-safe `.partial` promotion, and verified on-demand hydration.

## 1. Define a three-tier topology and headroom guard ladder

Map every storage tier with explicit free-space bands (`OK`, `WARN`, `BLOCK_WRITERS`, `CRITICAL`) and one sanctioned operation per tier:

| Tier | Role | Typical guard ladder | Sanctioned operations |
| --- | --- | --- | --- |
| **Tier 0 (Hot local)** | Primary workstation / build host | Alert early (e.g. `40 / 32 / 28 / 22 GiB` free on primary; higher floor on CI/build hosts) | Regenerable cache reclaim, CI packfile GC, temp-dir cleanup |
| **Tier 1 (Warm external)** | Attached SSD / shared external pool | Separate pool floor (e.g. `200 / 150 / 120 / 80 GiB` free) | Mount-marker check (e.g. `.mounted-ok`), warm staging, cold-offload conveyor |
| **Tier 2 (Cold encrypted cloud)** | Encrypted cloud object/drive remote | Live free-space query before offload | Streaming `.tar.zst` + `.manifest.json` + `.sha256` bundles, verified hydration |

Never guess free space or run unbounded recursive scans (`find ~`, `du ~`, `du <external-mount>`). Measure target volumes, local filesystem snapshots, swap usage, and unlinked open file descriptors (`lsof +L1`) directly.

## 2. Reclaim allowlisted regenerable caches before moving user data

Always check for active stop sentinels (`STOP`, `HALT`, `RECLAIM_IN_PROGRESS.json`, or `*.RECLAIM_IN_PROGRESS.json`) first. Any active hold is a hard stop.

1. **Preview in dry-run mode (0 bytes mutated):** list reclaimable bytes and skipped items across named regenerable cache labels only (refuse arbitrary paths).
2. **Apply bounded cache reclaim with fail-closed guards:** every live cache reclaim must enforce:
   - `O_NOFOLLOW` on every path segment (never follow symlinks).
   - Same-device mount boundary checks (never cross into mounted disk images or external volumes).
   - Active process and open-file checks (`ps` / `lsof`) so in-use caches or active CI checkouts are skipped.
   - Minimum age floor (for example `>= 2 hours`) and a strict no-`.git` directory guard.
3. **Consult the location ledger before searching any disk:** check your append-only data map first; if a path belongs to a restricted tenant or excluded scope, stop immediately (distinct refusal exit code). Never trust a top-level "personal" label without full-depth content screening.

## 3. Stream cold bundles to encrypted cloud with zero local staging

Never run bare `tar | zstd | rclone rcat` straight onto a final remote filename. Run a fail-closed streaming offload pipeline in this exact order:

1. **Check active holds at three boundaries:** check all hold sentinels (a) at entry, (b) immediately after remote absence probes before upload starts, and (c) immediately after remote stat probes right before every promotion move.
2. **Verify scope eligibility fail-closed:** run your restricted-scope classifier first (hard-stopping before consulting any offload queue manifest), and require an exact-location allowed classification or conflict-free `READY` manifest entry across all matching rows.
3. **Pin the source and take a zero-copy read-only snapshot:**
   - Pin ancestor directories via `dir_fd` with `O_NOFOLLOW`, and re-verify the canonical root `(st_dev, st_ino)` after eligibility checks and again before publication.
   - Create a same-volume copy-on-write read-only snapshot (for example APFS `clonefile` or ZFS/Btrfs snapshot) strictly **outside** the source tree so the live folder cannot drift while streaming and zero extra disk blocks are duplicated.
   - Compute a single size-aware deadline before screening begins.
4. **Screen 100% of snapshot bytes before uploading:**
   - Scan full file contents across UTF-8, UTF-16LE/BE, and BOM encodings for restricted tenant markers and raw secret patterns.
   - Detect and refuse opaque or nested binary containers by magic bytes and structure (not extension alone): SQLite databases, PDFs, Git `PACK` / zlib objects, compressed formats (`xz`/LZMA, `.Z`, `.br`, `7z`, RAR, DMG, Parquet, LZ4, CAB, XAR, AR), zstd skippable frames, prefixed ZIPs at arbitrary offsets, non-regular entries, and nested tar streams with trailing non-zero bytes past `last_member_end`.
5. **Stream to a run-owned `.partial` object with readback and manifest-first promotion:**
   - Acquire an exclusive destination lock so two runs cannot collide on the same target slug.
   - Stream `tar --no-xattrs | zstd | <encrypted-remote-rcat>` with standing bandwidth limits (for example throttled daytime, uncapped overnight) to `<dest>.<nonce>.partial`.
   - Verify stream readback integrity: track every archived file, mode, directory, and verify `max_nonzero_end <= last_member_end` with `>= 1024` zero EOF bytes.
   - Upload and read back the bundle manifest (`bundle-manifest.v1` with per-file hashes and total bytes) and `.sha256` sidecar **first**.
   - Persist a `0600` pre-promotion `PROMOTING` transaction receipt on disk so an interrupted run can revalidate and resume idempotently.
   - Promote companion sidecars first and the final `.tar.zst` archive last using `--ignore-existing`, verify final remote SHA-256 readback, then checkpoint the data-location ledger to `COMPLETED`.

## 4. Hydrate verified copies on demand

Treat cloud hydration as an explicit, fail-closed restore into a fresh directory:

1. **Pre-flight target space and scope:** check the location ledger and refuse restricted scopes; verify free space on the target volume exceeds the manifest's `total_bytes`; refuse if `<parent-dir>/<stem>` already exists.
2. **Verify before exposing:** download to staging, verify both the archive SHA-256 and every per-file SHA-256 against the manifest, and reject any archive entry containing `..`, leading `/`, or symlink escapes.
3. **Publish atomically:** extract with `O_NOFOLLOW` / `O_EXCL` atomic directory publication (or support `--no-extract` for archive-only retrieval when preserving links), write a `0600` hydration receipt, and record the hydrated path in the data map.

## 5. Keep deletion separate and verify with hermetic controls plus a live canary

- **Never combine offload with local deletion:** retiring local originals after cloud upload must be a separate post-verification pass requiring independent cloud readback, a proven hydration check, intact hold sentinels, and explicit approval.
- **Test hermetically first:** run offline positive and negative controls in a disposable `HOME` / ledger directory proving restricted scopes, mounted disk images, symlinks, corrupt SHA-256 digests, and mid-stream producer failures all fail loudly without touching live ledgers.
- **Verify with a live canary:** periodically stream a small synthetic canary bundle to the encrypted remote, hydrate it back with `--extract`, assert bit-exact SHA-256 equality, and purge only the canary object.

## Never

- Never stage multi-gigabyte archives on a low-headroom root disk when streaming directly to encrypted cloud storage is available.
- Never stream straight to a final remote object name without a run-owned `.partial` upload, collision lock, and readback verification.
- Never trust a top-level folder name as proof of safe scope without screening nested archives and binary containers.
- Never follow symlinks or cross mount boundaries into mounted disk images during cache reclaim or offload.
- Never delete local originals in the same pass as upload, and never mutate live data-map ledgers during tests or canaries.

## When to use

- Reclaiming disk space safely on a workstation or build machine running short on headroom.
- Offloading large cold directories to encrypted cloud storage without filling the root volume with temporary tarballs.
- Designing or auditing an automated storage tiering and on-demand cloud hydration workflow.

## How to use

1. Copy the `streaming-encrypted-cloud-tiering` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `streaming-encrypted-cloud-tiering` skill by name.
3. Example prompts:
   - "Use the streaming-encrypted-cloud-tiering skill to design a zero-staging `tar | zstd | rclone rcat` offload script with APFS snapshot screening, `.partial` manifest-first promotion, and negative-control self-tests."
   - "Audit our backup offload and restore scripts with streaming-encrypted-cloud-tiering for missing hold re-checks, symlink traversal risks, and unverified archive extraction."
