---
name: declarative-motion-library-gate
description: Propose, vet, accept, and regression-test reusable declarative motion-graphics primitives with multi-phase raster checks, safe-box clearance across aspect ratios, hash-bound acceptance, and deterministic font/layout regression tests.
---

# Declarative motion library gate

Programmatic charts, callouts, and explainer animations break quietly: an edit shifts text into the caption band, overlaps a speaker inset, renders a frozen frame with zero motion, or changes layout when a font updates. This method manages reusable motion graphics as declarative data behind a four-stage gate (`propose -> vet -> accept -> regress`) so no animation enters the library without reviewed visual evidence bound by content hash.

## 1. Define animations as safe declarative data

Represent each motion as a JSON specification containing a unique safe name (no path separators or traversal), a source description, and one or more declarative primitives (for example `handoff`, `bars`, `gap`, `inspect`, `compare`, `rank`, `stack`, `strike`, `ledger`, or a composed `sequence` of two to five primitives with strictly increasing normalized timestamps ending at `1.0`).

- **No arbitrary code execution:** The renderer and registry must interpret only allowlisted declarative primitives — never shell commands or evaluated expressions.
- **Bind visual meaning to real units:** Let the moving element express the actual transition (such as a document moving across a handoff, or two percentages sharing one scale with their difference shown in percentage points). Use percentage bars only for 0–100 values; use labeled comparisons for costs, counts, or queue states without inventing percentages.
- **Reserve compositor safe zones:** Compute safe drawing bounds from the target dimensions so motion graphics never collide with reserved speaker insets or bottom caption bands across landscape (`16:9`), portrait (`9:16`), and square (`1:1`) layouts.

## 2. Enforce short-form pacing and hook rules

When composing timed sequences for short video or explainer cuts:

- **Motion at frame 0:** Show evidence already in motion at `0.0s` — reject static fade-ins or frozen opening charts.
- **Prompt state change:** Deliver the first meaningful visual transition within `1.5s`, then introduce new visual information every `1.2–2.2s`.
- **Complementary callouts:** Keep opening callouts to 3–5 words that add context to narration and visual action rather than duplicating paragraphs.
- **Causal progression:** Sequence beats by obstacle and consequence (`but` / `therefore`) so each state change motivates the next reveal.

## 3. Run the four-stage library gate

Every new motion or material visual change moves through four explicit steps:

1. **`propose`:** Validate the input JSON schema, unique name, safe identifiers, unit constraints, and monotonic sequence timing, emitting a self-contained proposal artifact.
2. **`vet`:** Render multiple representative phases (for example five distinct timestamps across `0.0` to `1.0`) at every supported aspect ratio (`16:9`, `9:16`, `1:1`). Measure:
   - **Non-zero motion:** Changed pixel bounds across phases (reject frozen or zero-change charts).
   - **Safe-box clearance:** Zero glyphs or key graphics colliding with reserved caption or speaker regions, and zero out-of-bounds labels.
   - **Content hashes:** Compute SHA-256 digests of both the proposal JSON and every rendered phase sample, writing them into the review artifact.
3. **Human or visual inspection:** Inspect the rendered phase samples and verify that labels, units, and visual movement faithfully represent the supplied source data (note that automated vetting checks visual mechanics, not whether the underlying draft claims are factually true).
4. **`accept`:** Recompute hashes of the proposal and rendered samples, verify they match the reviewed hashes byte for byte, require an unused library name (for new entries), and register the motion. Any post-review edit invalidates the hashes and requires a fresh `propose` and `vet`.

## 4. Keep a deterministic regression suite

Run `regress` after any change to a rendering primitive, layout calculator, safe-box constant, or font environment:

- Re-render every accepted motion in the library and compare against its accepted hashes and clearance checks.
- Include explicit negative controls that must fail vetting: a stale post-review edit, an unknown primitive, a path-like name, a frozen zero-motion chart, an out-of-bounds label, and non-monotonic sequence timing.
- **Font portability:** Different installed fonts alter raster output even for identical JSON. Pin a local font family, or isolate a project-local registry when moving to a different font environment and explicitly re-vet changed rasters.
- **Final-cut verification:** Because previews contain no synchronized speech, always recheck decoded frames after compositing the motion board with the real audio track, caption band, and presenter inset.

## Never

- Never accept a motion whose proposal or rendered sample hashes changed after review.
- Never allow a motion spec to execute shell commands, arbitrary scripts, or path traversals.
- Never ship a chart with invented percentages, a frozen opening frame, or text colliding with caption or speaker safe zones.
- Never treat a clean visual vet as verification of the underlying factual claims in the script.

## When to use

- Building or maintaining a reusable library of programmatic motion graphics, data animations, or explainer visual primitives.
- Preventing caption overlaps, frozen frames, or silent font/layout regressions across landscape, square, and vertical video formats.

## How to use

1. Copy the `declarative-motion-library-gate` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the declarative-motion-library-gate skill to design a propose/vet/accept/regress pipeline for our Pillow/FFmpeg explainer charts across 16:9 and 9:16."
   - "Use declarative-motion-library-gate to add multi-phase motion, safe-box clearance, and negative-control checks to our animation library."
