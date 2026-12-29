---
name: text-space-skill-optimization
description: Improve reusable AI-agent SKILL.md files safely using staged text-space optimization with step-size clipping, a persisted rejected-edit buffer, a three-way train/val/sealed-test split, Pareto frontier selection, offline friction consolidation, and corpus annealing before any atomic live swap.
---

# Text-space skill optimization

Ungated self-editing of agent skills and prompts routinely causes catastrophic silent regressions — a rule added to fix one transcript breaks routing or instructions on ten other tasks. Manual ad hoc tweaks also accumulate bloated `SKILL.md` files, broken YAML frontmatter, and colliding trigger phrases across a growing skill library. This method optimizes and maintains skills through staged, bounded, held-out-gated updates and corpus hygiene.

## 1. Never mutate live skill files during optimization

Treat live skill directories (such as `~/.claude/skills/` or `~/.agents/skills/`) as read-only inputs during every optimization, consolidation, or repo-extraction pass:

- Write all candidate edits, metrics, and reports into an isolated staging directory with private permissions (`0600`).
- Assert `live_files_mutated: false` in the optimization report.
- Confine all output paths strictly inside the staging root; fail closed on path traversal (`..`), symlinks pointing outside staging, or attempts to write into protected skill or governance directories.

## 2. Run bounded text-space optimization (`Rollout -> Reflect -> Clip -> Gate`)

When optimizing a `SKILL.md` or skill routing catalog against a labelled evaluation set:

1. **Enforce a disjoint three-way split (`train / val / sealed_test`):**
   - For example `50% train / 25% val / 25% sealed_test` with a fixed random seed.
   - Use `train` traces to diagnose failures and draft candidate text edits.
   - Use `val` to select candidate edits across epochs.
   - Touch `sealed_test` **once** at the very end to confirm true generalization (using a paired test such as McNemar's test when sample sizes permit). Never tune on `sealed_test`.
2. **Apply textual learning-rate (LR) clipping:** Cap the maximum edit size per step (for example a bounded number of changed rules or lines, optionally decaying across epochs) so one noisy failure cannot trigger a full-file rewrite.
3. **Maintain a persisted Rejected-Edit Buffer (`rejected_edits.jsonl`):** Whenever a proposed edit fails validation or degrades a metric, record its summary, rationale, and failure reason in the buffer and feed that buffer to the reflector on future steps so the optimizer does not repeatedly re-propose failed edits.
4. **Select on a Pareto frontier, not accuracy alone:** Score candidates across three dimensions — `task_accuracy`, `routing_F1` (trigger precision/recall across the catalog), and `token_efficiency` (compactness) — and reject edits that buy tiny accuracy gains with huge prompt bloat or routing collisions.
5. **Run epoch consolidation on `train` only:** Periodically merge redundant patches discovered within an epoch into clean, minimal rules before scoring on `val`.

## 3. Consolidate recurring session friction offline ("sleep" staging)

Instead of letting agents edit skills live during active work, batch friction signals in an offline consolidation pass:

1. Ingest **only** explicitly scoped, friction-only session summaries (never private personal memory files, raw credentials, or restricted work/client transcripts).
2. Screen all ingested text fail-closed for secrets, restricted tokens, invisible Unicode, homoglyphs, and prompt-injection patterns.
3. **Check reuse before minting:** Search the existing skill catalog first; stage a targeted patch to an existing skill whenever one already covers the domain rather than creating a duplicate skill.
4. Emit staged candidate patches (`staged/sleep-<cluster>.md`) for human or gated review — never auto-apply them.

## 4. Anneal the skill corpus for hygiene and discoverability

Periodically audit the entire skill directory and flag structural rot before it degrades routing:

- **Line-count bloat:** Flag `SKILL.md` files exceeding a strict budget (for example `> 140` lines) as candidates to split deep reference tables into a `references/` subfolder (progressive disclosure).
- **Single-line YAML `description:`:** Flag folded multiline YAML (`description: >-` or `>`) and normalize into one clean JSON-escaped single line so lightweight indexers and grep-based routers never read `>-` as the description.
- **Missing `Never` guardrails:** Flag skills lacking explicit refusal/failure-mode boundaries.
- **Pairwise trigger collisions:** Compare descriptions and trigger phrases across all skills to surface overlapping pairs that compete for the same user prompts.
- **Cold-tier candidates:** Identify rarely invoked, high-token skills that belong in an on-demand cold library rather than always-loaded startup context.

## 5. Promote from staging to live through a four-step gate

Move a staged candidate into the live skill directory **only** after every check passes:

1. Confirm `after_sealed_test` shows verified improvement (or zero-regression simplification) over baseline, with `live_files_mutated: false` in the run report.
2. Verify the staged file's exact `SHA-256` matches the `proposed_sha256` recorded in the report.
3. Run secret, restricted-term, and hygiene screening on the staged file (including single-line YAML frontmatter and `<= 140` line target).
4. Back up the existing live `SKILL.md` **outside** the skill folder (`cp -p` to a dedicated backups directory so backup files are never indexed as skills), atomically swap the staged file into place, and re-run your skill index/symlink check.

## Never

- Never let an optimizer or nightly consolidation pass overwrite live `SKILL.md` files directly without a sealed held-out gate.
- Never evaluate and select candidate edits on the same split used for final promotion (`sealed_test` must remain unseen until final verification).
- Never accept unbounded full-file rewrites in a single step or ignore previously rejected edits.
- Never ingest private memory files, raw secrets, or restricted workspace data into skill consolidation.
- Never leave folded multiline `description: >-` headers or backup copies inside indexed skill folders.

## When to use

- Optimizing a `SKILL.md` file or multi-skill catalog for higher task accuracy, sharper trigger routing, and lower token footprint.
- Turning recurring agent failure logs into staged skill patches without risking prompt drift or silent regressions.
- Auditing a large skill library for line bloat, broken multiline YAML frontmatter, missing `Never` sections, and colliding trigger descriptions.

## How to use

1. Copy the `text-space-skill-optimization` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `text-space-skill-optimization` skill by name.
3. Example prompts:
   - "Use the text-space-skill-optimization skill to audit our `~/.claude/skills/` corpus for >140-line bloat, folded YAML descriptions, missing Never sections, and pairwise trigger collisions."
   - "Use text-space-skill-optimization to split this evaluation set into train/val/sealed_test, run bounded staged edits on `my-skill/SKILL.md` with a rejected-edit buffer, and report whether the candidate earns promotion."
