---
name: subtractive-product-upgrade-audit
description: Upgrade a feature, page, dashboard or workflow by deleting friction and filler first, then proving every control really works, migrations roll back safely, and dependency licenses are commercially usable.
---

# Subtractive product upgrade audit

A real "10x" upgrade multiplies value while cutting clicks to value, latency, dead controls and filler. Adding cards, effects, copy or thin wrappers is fake improvement. On any feature build, UI/UX upgrade, dashboard audit, refactor or AI workflow, hit at least two structural multipliers and **delete before you add**.

## 1. Plan and subtract first

1. Restate the real bottleneck. Challenge weak premises in the request directly.
2. List what to **delete**: dead code, extra clicks, redundant steps, slow paths, decorative blocks.
3. Capture a baseline before changing anything: clicks to first value, load/response time, a screenshot set at desktop and a true mobile emulation (use the test framework's device emulation, not just a narrow window), and any existing test pins.

## 2. Usability and speed rules

- Reversible exploration should give value in 0-1 clicks and under about 400 ms: smart defaults, one-click copy, resume where the user left off, keyboard shortcuts.
- Keep deliberate friction (confirmation, cost, provenance) on irreversible spend, sign-in, delete and publish actions. Never strip it in the name of speed.

## 3. Every-control truth contract

Every button, form, tab and dashboard control must either perform a real state change or show an explicit "not ready / failed" state. Zero dead handlers, zero silent 409/503/no-ops, zero swallowed fetch errors. Test each control live at desktop and mobile widths, including double-click, bad input and error responses.

## 4. Four-layer filler audit (source AND rendered output)

Lint the rendered page bytes, not just source, so runtime strings cannot slip through.

- **UI:** no em-dashes in UI copy, no numbered section eyebrows, no decorative gradient blobs or pulsing status dots, no leftover starter-template assets, no horizontal overflow at 390 px wide, no console errors or 404s.
- **Copy:** no filler words ("seamless", "supercharge", "unlock", "empower"); every displayed number matches the real computation exactly.
- **Code:** single source of truth, validate at boundaries, no empty `catch`/`except: pass`, no arbitrary sleeps, a warm last-known-good cache for slow reads.
- **Reasoning:** no happy-path-only tests, no self-graded "verified", no demo that breaks on double-click or a bad payload.

## 5. Migration and rollback gate

For any schema or storage change, prove **forward upgrade and then rollback and re-upgrade** all preserve existing user rows. New `NOT NULL` columns need a safe default or a two-phase backfill. No unguarded `DROP TABLE`.

## 6. License hygiene gate

Before adopting any package, model weight, dataset or code pattern, check its license against your distribution plan. For commercial products, block copyleft network or source-available traps (AGPL, GPL, SSPL, non-commercial Creative Commons) unless explicitly cleared; extract ideas clean-room only.

## 7. Workflow with AI components

Refuse thin wrappers around a model call. Prefer deterministic code first, a small calibrated classifier second, a frontier model last, plus an auditable feedback loop so run 100 is measurably better than run 1.

## 8. Attack and ratchet

1. Build scoped: delete first, then improve at least two axes, with positive and negative tests.
2. Re-measure against the baseline and report the before/after delta honestly.
3. Have a **different model family or fresh-context reviewer** try to refute the result. Default stance: not verified until they reproduce it.
4. Turn every catch into a permanent fast regression test.

## When to use

- Redesigning a page, dashboard, onboarding flow or internal tool that feels clunky or slow.
- Before shipping a refactor that touches a schema, storage or dependencies.
- Auditing an AI-built UI for dead buttons and filler.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `subtractive-product-upgrade-audit` skill by name.

Example prompts:

- "Use subtractive-product-upgrade-audit on our settings dashboard. List what to delete first, then click every control at mobile and desktop widths."
- "We're adding a column and swapping a dependency. Run the migration rollback and license gates from subtractive-product-upgrade-audit before I merge."
