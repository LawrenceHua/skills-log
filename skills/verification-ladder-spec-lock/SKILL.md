---
name: verification-ladder-spec-lock
description: Define what "verified" and "done" mean with a five-level ladder (spec lock, fast deterministic gate, scoped adversarial review, staging user path with fault injection, live production plus a watchdog), lock the spec before building, and turn every caught bug into a permanent check.
---

# Verification ladder and spec lock

"Verified" is used loosely. Passing unit tests on a branch is not the same as working for a user in production. This skill names the levels, requires work to claim only the level it reached, and moves effort earlier so builds converge in one pass instead of bouncing through slow late checks.

## 1. The ladder

| Level | Name | Typical time | What it proves | Allowed claim |
|---|---|---|---|---|
| L0 | Pre-build spec lock | 10-30 s before the first edit | Acceptance criteria, existing contract tests, failure modes and quality bar are fixed up front | `SPEC-LOCKED` |
| L1 | Deterministic gate | seconds, no model cost | Types, lint, syntax, secret scans, existing contract pins, schema parity, unit controls | `VERIFIED-L1` |
| L2 | Scoped adversarial review | 30-90 s | A fresh reviewer from a different model family attacks only the risky hunks (auth, money, data integrity, quota and timeout paths) with runtime probes | `VERIFIED-L2` |
| L3 | Staging or preview user path | 15-45 s | A real browser or client runs real journeys, checks screenshots at phone and desktop widths, and injects real faults (offline, quota exhausted, 503) | `VERIFIED-L3` |
| L4 | Live production plus watchdog | 10 s plus continuous | Live checks pass after the deploy, and a scheduled watchdog repeats those exact checks without painting itself green | `VERIFIED-L4` / `DONE` |

**Hard rule:** user-facing work is only `DONE` at L4. Anything below must state its ceiling, for example "VERIFIED-L2, awaiting CI and production deploy". Never write a bare "verified".

## 2. Lock the spec first (L0)

Verification feels slow when it is serial and reactive: build loosely, wait for CI, wait for a full review, discover a pinned contract was broken, rework. Invert it. Every non-trivial brief opens with a six-part spec:

1. **Observable outcome.** The exact URL, version id or user action that must work.
2. **Contract pins to preserve.** Search existing tests and contracts first and list the exact files, so the builder cannot break a pinned behavior unknowingly.
3. **Negative controls and fault modes.** Name the real failures to inject: quota exhausted, missing auth, stale cursor, disabled feature.
4. **Hard boundaries.** The exact paths that may change and the actions that are off limits.
5. **Fast local commands.** The two or three checks (about 15 seconds total) the builder runs before handing off.
6. **One quality delta.** A single adjacent improvement or latent defect to catch unasked, such as a regression sensor or a shared root cause behind the symptom.

## 3. Tier the checks by cost

- **Seconds, no model:** deterministic code first. Exact checks are exact.
- **Seconds, local:** targeted contract tests, headless browser smoke, design or lint graders.
- **Tens of seconds, a second model family:** adversarial review scoped to the risky hunks, or to inputs the cheap tiers could not decide. Never spend fifteen minutes re-auditing untouched boilerplate.

## 4. Ratchet every catch

When L2, L3, L4 or a person catches a defect, convert it into both:

- a permanent **L1 test** that runs in seconds forever, and
- an **L4 watchdog probe** so drift is caught before a person sees it.

## 5. Milestones with proof

For long builds, report at four checkpoints, each with its evidence attached:

| Checkpoint | Meaning | Proof |
|---|---|---|
| 25% | Spec locked and root cause proven | baseline probe output, contract pins, ownership claim |
| 50% | Implemented and L1 green | changed files and the passing command output |
| 75% | L2 and L3 green | reviewer receipt with zero high-severity findings, screenshot or fault-injection proof |
| 100% | L4 verified and watchdog wired | live post-deploy check, watchdog receipt, new regression test |

Append each milestone to an append-only, hash-chained log so a later reader can verify it was not rewritten.

## When to use

- Before any substantial feature, platform or agent build.
- When "done" and "verified" are being used for work that only passed local tests.
- When late-stage failures keep forcing rework that earlier checks would have caught.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `verification-ladder-spec-lock` skill by name.

Example prompts:

- "Use verification-ladder-spec-lock to write the L0 spec for adding email export, then tell me which level each of our current checks reaches."
- "Use verification-ladder-spec-lock to relabel this status report so every claim states its ladder level and what is missing for L4."
