---
name: severity-tiered-review-convergence
description: Stop multi-model code review loops from running endlessly without lowering safety bars by freezing acceptance criteria before round 1, separating hard P0/P1 blockers from P2/P3 residual debt after round 3, capping rounds at 5 (3 full + 2 delta), and enforcing ten anti-gaming controls.
---

# Severity-tiered review convergence

An unconstrained adversarial reviewer can find edge-case polish forever, stalling a shippable change past round 12 or round 20. An unconstrained builder, given a flat round cap, can game convergence by downgrading real bugs or waiting out the clock. This method replaces both failure modes with a severity-tiered finite state machine and explicit anti-gaming rules.

## 1. Freeze the acceptance contract before round 1

Before the first review pass begins, record a fixed contract in the review thread or handoff artifact:

- Base commit SHA and exact candidate commit SHA under review.
- Supported environments, operating assumptions, and out-of-scope surfaces.
- Required invariants and mandatory test commands.
- The four-tier severity rubric below.
- The independent verifier model family (distinct from the builder family).

Once frozen, the acceptance bar cannot be weakened mid-loop. If requirements genuinely change, cut a new contract and reset cleanly.

## 2. Enforce hard severity floors

Classify every finding by credible impact and reachability, never by round number or deadline pressure:

| Tier | Definition | Blocking rule |
| --- | --- | --- |
| **P0** | Unauthorized access or secret leak, irreversible data loss or corruption, money-movement defect, unrecoverable failure, or irreversible external mutation | Always blocks every round |
| **P1** | Reachable crash, deadlock, incorrect durable state, broken auth or recovery path, or regression on a promised user journey under a single ordinary fault | Always blocks every round |
| **P2** | Demonstrably contained and recoverable defect, defense-in-depth hardening requiring two independent faults, or degraded behavior with a verified fallback | Blocks in R1-R3; logs to the residual debt ledger after R3 |
| **P3** | Cosmetic polish, maintainability refactor, or speculative scenario outside the frozen operating assumptions | Never blocks after R3; log to backlog |

## 3. Run the 3-full + 2-delta state machine

Use a hard cap of **5 rounds** for production or cross-module code (`R1-R3` full scope, `R4-R5` delta only), and **2 rounds** (`R1` full + `R2` delta) for local scripts or documentation.

1. **Rounds 1-3 (full-scope adversarial discovery):** Reviewers audit the full candidate diff against the frozen contract, threat model, and boundary conditions. Fix all confirmed P0, P1, and in-scope P2 findings, commit to a fresh SHA, and re-run required tests.
2. **Rounds 4-5 (delta + open P0/P1 blockers only):** Scope review strictly to open P0/P1 findings from earlier rounds, the new delta diff, and its direct callers.
   - Any newly noticed P2 or P3 item goes straight to the residual debt ledger with an owner and reopen trigger; it **cannot** reopen broad review.
   - Any newly raised P0 or P1 in R4-R5 must include a failing test or a step-by-step execution trace confirmed by a second independent reviewer or model family.
3. **Terminal states after R5 (zero automatic R6):** Every review ends in exactly one state:
   - **`VERIFIED`**: zero open P0/P1 findings, all mandatory gates green on the exact candidate SHA, and residual P2/P3 items recorded in the debt ledger.
   - **`BLOCKED`**: at least one confirmed P0 or P1 remains open; halt and report the exact blocker and failing evidence.
   - **`REDESIGN`**: the design keeps generating new P0/P1 defects under patches; split, cut, or replace the mechanism. The round counter resets to R1 **only** if the redesigned diff is strictly smaller or simpler than the prior attempt.

Never ship a change simply because the round budget ran out.

## 4. Apply ten mandatory anti-gaming controls

Prevent builders and reviewers from eroding the stop rule:

1. **Independent severity ownership:** The independent verifier sets severity. The builder may dispute with evidence, but **never** approves its own downgrade; lowering a P0 or P1 requires a second independent model family (or human reviewer) plus a written justification.
2. **Sticky highest severity:** Retain `original_severity`, `max_severity`, and `current_severity` in the finding log so prior escalations stay auditable.
3. **Hard impact floors:** Credible unauthorized access, durable corruption, data loss, and supported-path crashes can never be scored down to P2.
4. **Evidence-bound downgrades:** Downgrading requires proving a precondition is impossible or demonstrating verified containment and recovery; failing to reproduce an intermittent bug once is not grounds to downgrade.
5. **Separate uncertainty from severity:** An unproven catastrophic concern becomes `POTENTIAL_P0 / INCONCLUSIVE` with a bounded investigation task rather than being quietly labeled P3.
6. **Aggregate interacting P2s:** Two or more related P2 findings that combine into a reachable P1 failure automatically promote to P1.
7. **Immutable test history:** Removing assertions, loosening thresholds, or adding skipped tests during review rounds requires explicit independent approval.
8. **Exact candidate SHA binding:** Passing tests or approvals from an earlier commit never close findings on modified code.
9. **Anti-reviewer-shopping:** Builders cannot swap out a strict verifier for a permissive one mid-loop.
10. **Persistent residual debt ledger:** Deferred P2 findings keep their original ID, creation date, owner, and reopen trigger across releases so debt stays visible instead of vanishing at merge time.

## 5. Residual debt entry format

Record every deferred P2/P3 item in a durable ledger (for example `docs/residual-debt.md` or an issue tracker) with:

- Finding ID and original/max severity
- Exact file/symbol and commit SHA where observed
- Proof of containment or why two independent faults are required
- Named owner and concrete reopen trigger (for example "reopen if endpoint becomes public or concurrency increases")

## Never

- Never ship a branch because review rounds hit R5 while a confirmed P0 or P1 remains open.
- Never allow the builder agent or builder model family to downgrade its own P0/P1 findings.
- Never let cosmetic P3 polish or speculative P2 defense-in-depth restart broad full-scope review past round 3.
- Never open an automatic round 6 on the same design instead of terminating as `BLOCKED` or `REDESIGN`.
- Never weaken or delete existing test assertions to clear a round.

## When to use

- Multi-model or multi-agent code review loops that keep churning past round 4-5 on low-severity edge cases.
- Setting up an autonomous build-and-verify pipeline that needs to converge reliably without sacrificing security or correctness.
- Auditing why a change shipped with unverified downgrades or disappeared deferred findings.

## How to use

1. Copy the `severity-tiered-review-convergence` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `severity-tiered-review-convergence` skill by name.
3. Example prompts:
   - "Use the severity-tiered-review-convergence skill to freeze our acceptance contract for this branch, classify all open review findings into P0-P3, and run round 4 as a delta-only P0/P1 pass."
   - "We are on round 7 of an AI review loop. Use severity-tiered-review-convergence to triage every open finding with anti-gaming rules, log valid P2/P3 items to the residual debt ledger, and decide VERIFIED, BLOCKED, or REDESIGN."
