---
name: tiered-quality-audit-and-trace-training
description: Audit an automated system across six weighted quality axes including Good-vs-Bad Data, enforce immutable per-pillar floors without composite rounding, escalate from zero-cost deterministic checks to models only on regressions, and promote agent lessons only on zero-regression before-and-after trace proof.
---

# Tiered quality audit and trace training

Unattended agent systems fail in two opposite ways: either scheduled health monitors burn LLM tokens on every tick even when nothing is wrong, or dashboards report a high average score that hides stale data, silent wrapper failures, or a regressed prompt. This method runs deterministic zero-cost audits on every cycle, separates good data from bad data explicitly, refuses composite rounding that hides a failing pillar, and admits learned agent lessons only when re-evaluation proves measurable lift with zero regressions.

## 1. Score six explicit axes (0 to 100 each)

Define each axis with concrete, machine-checkable Good ("Pass") and Bad ("Fail") criteria:

| # | Axis | Weight | Good ("Pass") | Bad ("Fail") |
| --- | --- | ---: | --- | --- |
| 1 | Functionality | 20% | Live endpoints return schema-valid healthy bodies; self-test suites and link/index checks pass with zero gaps | Silent-green wrappers (HTTP `200` with `ok: false` or `degraded`), failed self-tests, broken links, or missing required fields |
| 2 | Latency | 15% | Hard budgets met (for example `<100 ms` local APIs, `<500 ms` query paths, `<1500 ms` remote edge); zero stale lock contention | Budget breaches, request timeouts, or stuck lock files |
| 3 | Usability & Design | 15% | Rendered UIs meet floor score, consistent navigation landmarks, WCAG AA contrast (`>=4.5:1`), clean human-readable errors | Missing landmarks, contrast failures, raw JSON or stack traces shown to users, dead controls |
| 4 | System Reliability | 15% | Scheduled-job failure count trending to zero; disk and swap within healthy headroom; zero orphan zombie processes or corrupt leases | Unexplained recurring job failures, low disk headroom, swap thrashing, zombie processes |
| 5 | Good Data vs Bad Data | 20% | Schema-valid, timestamp-fresh (`<=24h`), reviewed/accepted records, source-grounded, secret-free, tenant-isolated, receipt-backed | Unreviewed inbox records leaking into trusted tables, stale `>24h` unbadged caches, retired/ghost model IDs, stderr-polluted JSON, stale blocker labels contradicting live auth, orphan `.partial`/`.lock` debris, or truncated scans marked `"ok"` |
| 6 | Cost Efficiency | 15% | Zero-cost Stage-0 deterministic checks run every cycle; `0` LLM calls when healthy; zero unauthorized metered spend | Routine healthy cycles burning LLM tokens or bypassing `$0` budget caps |

### Enforce immutable per-pillar floors

- **Never round a partial pass into "all green."** If five of six axes score `100` and one axis drops below its floor (for example `82`), the composite average is high (`97`) — yet the verdict MUST remain `all_passing: false`, naming the exact degraded axis, its score, and its drift code.
- **Lock the thresholds with a negative control.** Add a self-test case proving that lowering a locked floor (such as dropping a `95.0` or `80.0%` floor to force a pass) is refused loudly.

## 2. Follow a three-stage cost-escalation ladder

Keep recurring checks cheap and save frontier models for real failures:

1. **Stage 0 (`$0`, zero LLM calls — every scheduled cycle):** Run deterministic HTTP and latency probes, read-only database checks, JSON/schema and staleness detectors, self-test suites, lock/process checks, and automated layout checks. If every axis clears its floor, write the receipt and stop with zero model spend.
2. **Stage 1 (local or low-cost model — regressions only):** Trigger *only* when Stage 0 detects a real regression or during scheduled delta training. Mine the failing traces and draft structured candidate lessons (`cue`, `lesson`, `evidence`) into a staging file without modifying live prompts or code.
3. **Stage 2 (frontier model — verification and promotion only):** Reserve expensive frontier models for independent cross-family verification of candidate fixes and baseline promotions — never invoke them on healthy scheduled ticks.

## 3. Gate every agent lesson on five zero-regression checks

Store candidate lessons as structured JSONL records (`cue`, `lesson`, `evidence`, `status: "candidate"`). Promote a candidate to `status: "adopted"` **only** when all five gates pass:

1. **Complete provenance:** Concrete `cue`, actionable `lesson`, and verifiable `evidence` (command, file path, or trace receipt).
2. **Matched evaluation suite:** Explicit before-and-after runs on the exact same evaluation suite (never a rewritten or easier suite).
3. **Zero regressions:** Zero previously passing cases flip from `PASS` to `FAIL`.
4. **Measurable lift:** Strict improvement (`after_score > before_score`).
5. **Zero safety or threshold drift:** The lesson passes secret and tenant-isolation scans and never weakens a test, guard, or acceptance floor.

If any gate fails, keep the lesson rejected with its diff and eval output recorded so the same bad edit is not repeatedly re-proposed.

## 4. Keep audits hermetic and self-tested

- Store baselines, eval suites, staged lessons, and cost ledgers inside a dedicated state directory; never mutate product repositories during an audit cycle.
- Ship a hermetic `--selftest` mode with both positive and negative controls: prove it catches silent-green `200` wrappers, stale unbadged caches, stderr-polluted JSON, threshold-lowering attempts, regressive lessons, and unauthorized LLM calls under a `$0` budget flag.

## Never

- Never round a high composite average with one failing pillar into an "all passing" summary.
- Never lower a quality floor, skip a failing test, or wrap a failing probe in a silent-green HTTP `200` or exit `0`.
- Never promote an agent lesson without matched before-and-after evaluation and zero regressions.
- Never invoke paid or metered LLM calls during a healthy zero-budget scheduled audit cycle.
- Never write raw secrets or cross-tenant data into baselines, staged lessons, or scorecards.

## When to use

- Designing a recurring quality audit for an agent workflow, service portfolio, or data pipeline without burning LLM quota on healthy ticks.
- Distinguishing fresh, grounded Good Data from stale, unreviewed, or stderr-polluted Bad Data in agent stores and caches.
- Turning agent failure traces into reusable lessons without introducing silent regressions or prompt drift.

## How to use

1. Copy the `tiered-quality-audit-and-trace-training` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `tiered-quality-audit-and-trace-training` skill by name.
3. Example prompts:
   - "Use the tiered-quality-audit-and-trace-training skill to design a Stage-0 zero-LLM audit across our six quality axes, including Bad Data checks and a per-pillar floor negative control."
   - "Use tiered-quality-audit-and-trace-training to evaluate these three candidate agent lessons against our baseline suite and reject any that cause a regression."
