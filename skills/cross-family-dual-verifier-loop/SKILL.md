---
name: cross-family-dual-verifier-loop
description: Run non-trivial engineering, security, UI, and media changes through a cross-family builder and dual-verifier loop with a five-anchor handoff packet, Retina DPR-2 multimodal visual defect capture, archive-first workspace teardown, and fail-closed retired-model alias refusal.
---

# Cross-family dual-verifier loop

A model family that builds a change tends to share the same blind spots when checking it, and a single reviewer that only reads a prose summary inherits whatever the builder omitted. This method separates building from verification across independent model families, pairs a fast diff-and-vision verifier with a deep security-and-architecture verifier, requires Retina-calibrated visual proof for UI changes, and archives every diff and screenshot before tearing down temporary workspaces.

## 1. Assign distinct model families and probe liveness first

Assign roles so no model family verifies its own edits:

| Role | Responsibility | Separation rule |
| --- | --- | --- |
| Builder | Scoped implementation in an isolated branch or worktree, local unit/lint checks, and artifact capture | May label work `CODE-SHIPPED-NOT-VERIFIED`, never `VERIFIED` |
| Verifier A (diff + vision) | High-throughput unified diff review, negative-control checks, and multimodal inspection of desktop and mobile screenshots | Must be a different model family from the Builder |
| Verifier B (architecture + security) | Deep state-machine, security, concurrency, and specification audit on the exact commit | Must be a different model family from the Builder (and ideally from Verifier A) |

Before dispatching to any model or CLI backend, run a live liveness check or inspect a fresh call receipt. Never assume a quota reset or an unprobed model identifier works.

### Fail-closed retired-model alias guard

Model retirements often sneak back in through provider prefixes, underscores, or dots (for example `provider/org/retired-model-v1.0` or `retired_model_v1`). Normalize every requested model string before dispatch by lowercasing, replacing underscores and dots with hyphens, splitting on `/`, `:`, `@`, and whitespace, and rejecting any match against a maintained retired-model blocklist.

Include a negative-control test proving that prefixed, dotted, and underscored aliases of a retired model are refused while an active model passes.

## 2. Five-stage execution cadence

1. **Scope, isolate, and back up.** Work on a dedicated feature branch or temporary git worktree rather than `main`. Back up any non-versioned config or script before modifying it (`cp -p <file> <file>.bak-<timestamp>`).
2. **Build and run local checks.** Implement the scoped change, add positive and negative-control tests, run typechecks, linters, and secret scans, and save post-commit diffs and fresh screenshots into a durable output directory outside the temporary worktree.
3. **Emit the five-anchor handoff packet.** Send the verifiers ONLY raw artifacts and reproducible facts (never builder rationalizations or summaries claiming everything is fine). Every handoff packet must include:
   - Exact repository/worktree path, branch name, base commit SHA, and post-edit `HEAD` commit SHA.
   - Verbatim unified diff path(s) and their SHA-256 digests (both cumulative and current-round delta).
   - Exact post-commit command lines run and measured pass/fail counts (never pre-edit logs).
   - Live probe metrics where applicable (HTTP responses, layout geometry JSON, contrast ratios, audio/video sync delta).
   - Durable report path, SHA-256 digest, backup paths, and the explicit label `CODE-SHIPPED-NOT-VERIFIED`.
4. **Loop on hostile dual verification (default `REFUTED`).** Give both verifiers a default stance of `REFUTED` until they reproduce the checks and inspect the diffs and screenshots themselves. For every finding returned:
   - Fix the defect in a new commit on the feature branch.
   - Re-run tests and re-capture fresh screenshots from the new `HEAD`.
   - Re-submit an updated five-anchor packet referencing the new commit SHA and delta diff.
   - Repeat until both verifiers return `FINDINGS: NONE` and `VERDICT: VERIFIED` against the exact same `HEAD` SHA.
5. **Archive before tearing down isolated workspaces.** Before deleting a temporary worktree, branch workspace, or ephemeral worker container, verify on disk that every final unified diff, screenshot, and verification report exists in the durable archive directory with matching SHA-256 digests. Release any active file leases only after archiving succeeds.

## 3. Retina DPR-2 visual calibration and multimodal defect capture

Unit tests and `overflow == 0` checks miss rendered UI defects such as low-contrast buttons, mid-tile scroll clipping, misaligned card baselines, and narrow-grid overlaps. On every UI or visual change:

1. **Calibrate for 2x Retina captures.** When capturing screenshots at `deviceScaleFactor = 2` (or native 2x HiDPI snapshots), pass the device pixel ratio (`--dpr 2`) to automated layout and contrast checks so touch-target floors (at least `44px` logical CSS pixels), spacing thresholds, and per-line WCAG 2.1 contrast math evaluate logical pixels rather than raw 2x backing pixels.
2. **Pair with a uniform-blank negative control.** Verify that your screenshot pipeline rejects a uniform blank or single-color image so a broken renderer cannot pass silently.
3. **Capture both viewports and expanded interactive states.** Hand the multimodal verifier fresh post-fix PNGs at both desktop (`1440x900`) and mobile (`390x844`) widths covering expanded interactive states (open pickers, dialogs, light and dark themes, semi-transparent chips, and footers) alongside live DOM geometry JSON (`horizontal_overflow_px == 0`, zero element overlaps, and aligned column headers).
4. **Require grounded defects.** Instruct the vision verifier to cite visible coordinates or element text, user impact, and a concrete fix rather than vague style prose. After fixing any visual defect, re-render fresh exact-SHA screenshots and re-verify.

## 4. Mandatory negative-control gates

Before accepting `VERIFIED`, confirm each applicable gate has a failing negative control:

| Gate | Negative control that must fail |
| --- | --- |
| Retired-model refusal | Provider-prefixed, dotted, or underscored alias of a sunset model is rejected |
| Visual blankness & contrast | Uniform blank image fails capture validation; low-contrast light/dark chip fails DPR-2 contrast check |
| Mobile layout geometry | Overlapping grid cells or horizontal overflow at `390x844` fails geometry assertion |
| Media & caption integrity | Frozen caption cue longer than `10s` or A/V drift above `50ms` fails; direct audio listen catches non-silent speech gibberish |
| Test isolation | Running the test suite leaves live production logs, state files, and alert channels untouched |

## Never

- Never allow a builder model family to mark its own output `VERIFIED`.
- Never pass builder prose rationalizations in place of raw diffs, commit SHAs, and fresh screenshots.
- Never route to a retired model alias or assume an unprobed model is live without a receipt.
- Never destroy a temporary worktree or worker workspace before archiving its diffs, screenshots, and reports and verifying their SHA-256 digests on disk.
- Never approve rendered audio or video from volume detection alone without checking caption timing, A/V sync, and direct playback.

## When to use

- Running multi-file engineering, security hardening, or UI polish with multiple AI models or subagents.
- Replacing single-model self-review with a reproducible dual-verifier loop that catches both code bugs and rendered visual defects.
- Auditing an existing multi-agent workflow that drops diffs on workspace teardown or lets UI regressions slip past unit tests.

## How to use

1. Copy the `cross-family-dual-verifier-loop` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `cross-family-dual-verifier-loop` skill by name.
3. Example prompts:
   - "Use the cross-family-dual-verifier-loop skill to package this feature branch into a five-anchor handoff packet and run a hostile diff and Retina DPR-2 screenshot review."
   - "Use cross-family-dual-verifier-loop to verify our mobile and desktop screenshots at 390x844 and 1440x900, and archive all diffs and SHA-256 receipts before cleaning up the worktree."
