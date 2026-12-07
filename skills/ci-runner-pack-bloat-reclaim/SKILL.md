---
name: ci-runner-pack-bloat-reclaim
description: Recover disk lost to accumulated Git packfiles in self-hosted CI runner checkouts by running Git's own garbage collection only when the runner is provably idle.
---

# CI runner pack bloat reclaim

A self-hosted runner reuses its checkout. Repeated shallow fetches can pile up many separate packfiles inside `.git/objects/pack`. No single file looks large, so top-level disk scans miss it. In one observed case, well over a hundred packs held more than 20 GiB and compacted to a few hundred MiB.

## 1. Measure

```sh
df -Pk "$HOME"
git -C <runner-checkout> count-objects -vH
```

Read `packs` and `size-pack`. Act only past a threshold you choose, for example 6 or more packs, or more than 1.5 GiB. Below it, do nothing and record that.

## 2. Gate before collecting

Skip the checkout, and say why, when any of these is true:

- the checkout is not on your explicit allowlist (check the real path and the remote URL, not the folder name);
- a runner job, `git` or build tool is active, or you cannot read the process list;
- a lock or in-progress file exists: `index.lock`, `shallow.lock`, `gc.pid`, `HEAD.lock`, `config.lock`, `packed-refs.lock` or `objects/pack/tmp_pack_*`;
- the checkout or its `.git` is a symlink, or uses an alternate object store you did not expect;
- there is not enough free space for repacking, which writes new packs before removing old ones.

## 3. Collect with Git, never with `rm`

Run `git -C <checkout> gc` with a time limit that kills the whole process group. Ignore inherited `GIT_*` environment overrides. Never delete files from `objects/pack` by hand; that corrupts the repository.

## 4. Verify and schedule

Rerun both measurements and report the change. If Git reports a smaller pack size but free space did not move, look for filesystem snapshots or swap growth.

For a recurring job: default to dry run, write a receipt per checkout (`gc_ok`, `below_threshold`, `skipped_active`, `refused`, `error`), and treat "skipped because busy" as healthy.

## Related: leaked temp sandboxes

Agent and build wrappers that create a temp directory per run and never remove it grow the same way. Remove only directories that match the exact name pattern, sit directly in your own temp directory, are older than a floor, are not referenced by any process or open file, and contain no `.git`. Do not follow symlinks.

## When to use

- A CI machine is losing disk and no large file explains it.
- A runner's work directory is far bigger than a fresh clone.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `ci-runner-pack-bloat-reclaim` skill by name.

Example prompts:
- "Use ci-runner-pack-bloat-reclaim to measure the pack count in each runner checkout, read-only."
- "Use ci-runner-pack-bloat-reclaim to write a dry-run-first maintenance script that never collects during a job."
