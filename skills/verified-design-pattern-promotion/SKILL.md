---
name: verified-design-pattern-promotion
description: Turn verified UI, visual, and UX improvements into a compounding reusable design-pattern library by tapping before/after artifact hashes, attaching witness evidence manifests for non-static checks, replaying the before baseline, requiring cross-family lift, and deduplicating promoted rules by four-field hash.
---

# Verified design pattern promotion

Teams and AI agents fix the same visual and UX defects over and over — weak hierarchy, faint contrast, cramped mobile layouts, hidden actions — or else they save unverified "design tips" that were never proven to improve a real deliverable. This method captures hash-bound before-and-after measurements on every deliverable, requires firsthand witness evidence for anything static tools cannot observe, and promotes a reusable craft pattern **only** when an independent audit proves measurable lift on the exact artifact.

## 1. Tap the deliverable before and after edits

Before polishing any user-facing deliverable (web page, app screen, dashboard, deck, document, video, or interactive card), record a baseline "tap" receipt and retain the `before` artifact snapshot with its dependencies:

- Compute the exact `artifact_sha256` of the deliverable (or a manifest hash for multi-file bundles).
- Record the surface type, target audience (`visitor`, `buyer`, `operator`, or `investor`), automated rubric score, per-dimension floor breaches, and the explicit list of **pending checks** that automated static tools cannot prove (for example native accessibility on a live device, video playback with overlays, or presentation-size slide legibility).
- After applying improvements, run the same tap on the `after` deliverable and preserve both receipts and their SHA-256 digests.

Give each surface one clear primary visual language rather than mixing conflicting styles across the same deliverable.

## 2. Attach firsthand witness evidence for pending checks

Automated HTML/CSS linters and static source scans leave real-world blind spots. Any pending check listed by the tap stays **provisional** — blocking a final top grade — until resolved by a hash-bound witness manifest (`review-evidence.json`):

```json
{
  "artifact_sha256": "<exact sha256 from the after tap>",
  "checks": [
    {
      "check": "<exact pending check name as written in the tap>",
      "evidence_file": "evidence/mobile-walkthrough.json",
      "sha256": "<sha256 of evidence_file>"
    }
  ]
}
```

Each referenced evidence file records:
- `artifact_sha256` (must match the `after` tap byte-for-byte)
- `check` (exact pending check name)
- `witness` (human reviewer or independent vision/QA lane)
- `method` (real browser session, device screenshot, 3-frame video contact sheet, presentation render)
- `observations` (concrete visual and interaction facts actually seen)
- `result` (`pass` or `fail`)

If any pending check remains unresolved or fails, the grade stays provisional and the deliverable cannot be marked complete.

## 3. Run an independent cross-family audit

Submit the `after` deliverable and witness manifest to an independent reviewer from a **different model family** than the builder (fail closed if `builder_family == verifier_family`):

- Verify both overall quality score (for example `>= 95/100`) and per-dimension floors (for example no single rubric dimension below `83.3%`).
- Require the independent reviewer to evaluate every witness observation directly against the rendered artifact, not rubber-stamp the builder's summary.
- Reject any audit whose `artifact_sha256` does not match the current `after` deliverable.

## 4. Replay the before baseline before promoting any pattern

Before a fix earns a place in your reusable design-pattern library (for example `references/upgraded-taste-patterns.jsonl`), validate an upgrade trace containing the `before` tap, the `after` independent audit, and **four structured craft fields**:

| Field | What it must state concretely |
| --- | --- |
| **`cue`** | The observable UI/UX symptom or anti-pattern that triggers this rule |
| **`rule`** | The exact design or interaction change to apply when the cue appears |
| **`diff`** | The concrete before-vs-after change that produced the verified lift |
| **`falsifier`** | A test or observation that would prove this rule hurt or does not apply on another surface |

Enforce all five promotion gates (dry-run first):

1. **Before-snapshot replay:** Re-run the tap against the retained `before` snapshot and verify its hash, baseline score, and floor breaches match the recorded trace exactly (preventing fabricated baseline numbers).
2. **Distinct artifacts:** Confirm `before_sha256 != after_sha256`.
3. **Independent cross-family verification:** Confirm `verified_label == "VERIFIED"`, `cross_family_verified == true`, and `builder_family != verifier_family`.
4. **Measured lift or closed floor:** Require a positive score lift with a strong post-edit score (for example `>= 90/100`) **or** proof that at least one rubric floor breach was closed (`after_floor_breaches < before_floor_breaches`) without introducing new breaches.
5. **Four-field deduplication:** Hash `(cue, rule, diff, falsifier)` (SHA-256) to deduplicate entries before appending to the pattern ledger.

## 5. Reuse and re-test on transfer

When planning the next deliverable, query the pattern ledger for matching `cue` entries and apply their `rule` early. Whenever you transfer a promoted pattern to a new surface type or audience, explicitly re-test its **`falsifier`** rather than assuming a rule proven on a landing page automatically works on a dense operator dashboard.

## Never

- Never promote a design opinion or unverified fix into the shared pattern library without replaying the before snapshot and confirming independent cross-family lift.
- Never allow the builder's model family to self-audit a deliverable or certify its own witness manifest.
- Never treat unresolved static-scan blind spots as passed; keep the grade provisional until hash-bound firsthand evidence resolves every pending check.
- Never accept a witness manifest whose `artifact_sha256` belongs to an older revision of the deliverable.
- Never apply a promoted pattern to a different surface type without checking its recorded `falsifier`.

## When to use

- Polishing web pages, native apps, dashboards, decks, or videos when you want verified improvements to compound across future projects.
- Preventing "design taste" files from filling up with vague, subjective, or contradictory rules.
- Enforcing firsthand visual and device evidence on checks that automated linters cannot observe.

## How to use

1. Copy the `verified-design-pattern-promotion` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `verified-design-pattern-promotion` skill by name.
3. Example prompts:
   - "Use the verified-design-pattern-promotion skill to tap our dashboard before and after our layout fixes, build the witness evidence manifest for the mobile interaction checks, and verify whether the upgrade qualifies for promotion."
   - "Review this proposed design-pattern entry with verified-design-pattern-promotion: replay the before snapshot hash, verify cross-family lift, and check that cue, rule, diff, and falsifier are concrete and non-duplicate."
