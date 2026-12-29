---
name: refusal-storm-circuit-breaker
description: Stop quota-exhausted or misconfigured model backends from generating thousands of wasted refusal runs and corrupting audit logs by writing two-phase requested-vs-observed receipts, separating quota/config/transient circuit states, coalescing blocked demand, fencing half-open probes, and flagging refusal storms in telemetry.
---

# Refusal-storm circuit breaker

When a multi-agent orchestrator or worker pool hits an exhausted quota (`429`), a broken CLI binary (exit `78` / bad flag), or an outage on one model seat, naive retry loops can generate hundreds or thousands of refused dispatch directories in a single day — burning scheduler slots, drowning telemetry, and leaving `model: "unknown"` gaps that hide real execution rates. This method enforces two-phase honest receipts, class-specific circuit breaking, fenced recovery probes, and refusal-storm telemetry.

## 1. Write two-phase honest dispatch receipts

Never conflate what a caller *asked* to run with what *actually* executed:

1. **Phase 1 — Admission receipt (written before launch):** Record `run_id`, `role`, `seat`, `caller`, `requested_model`, `binary_path`, `binary_version`, and `admitted_at` before spawning the worker or rejecting it at the gate.
2. **Phase 2 — Execution receipt (written strictly from live execution):** Record `observed_model`, `observed_family`, `status` (`ok`, `failed`, `refused`), `error_class`, and `verdict` **only** from the provider response or runtime telemetry actually observed.
3. **Never backfill `observed_model` from `requested_model`:** If a run was refused before execution or returned no model attribution, leave `observed_model` null/absent and record `status: "refused"` or `status: "failed"` with the exact cause.
4. **Refuse `VERIFIED` on missing or same-family attribution:** A verification verdict requires a populated `observed_model` and `observed_family` distinct from the builder's family.

## 2. Separate three failure classes in the circuit breaker

Treat different refusal causes with distinct open durations so healthy seats recover fast while exhausted or misconfigured seats stay quiet:

| Failure class | Trigger signature | Circuit open duration | Re-open / close condition |
| --- | --- | --- | --- |
| **Quota / billing exhausted** | HTTP `429` quota/window limit, monthly or weekly cap message | Open until the provider's stated reset timestamp (or conservative cooldown floor such as `6h-24h` if reset time is absent) | Single fenced probe after reset timestamp |
| **Config / binary mismatch** | Exit `78`, unsupported CLI flag, missing auth file, retired model ID | Hold open indefinitely until `binary_version` or config-file SHA-256 changes | Automatic reset only when binary/config generation hash advances |
| **Transient runtime fault** | Network timeout, `5xx`, sudden connection reset | Open after `3` failures inside a `10m` sliding window for a short backoff (`5m -> 15m -> 30m`) | Single fenced half-open probe after backoff |

## 3. Coalesce blocked demand instead of spawning refusal directories

When a seat's circuit is open:

- Reject new dispatch requests immediately in memory or via one lightweight lock-protected counter file per `(seat, open_window)` (incrementing `coalesced_refusals` and updating `last_caller` and `last_seen_at`).
- **Do not** create a new per-call run directory or spawn a subprocess for every blocked caller — turning 1,000 blocked attempts into 1 coalesced window summary keeps disk, inodes, and telemetry clean.
- Route eligible callers openly to an admitted fallback model family (recording the actual `requested_model` and `observed_model` of the fallback) rather than hammering the dead seat or silently substituting without logging.

## 4. Fence half-open recovery probes against interleaving races

When an open circuit's cooldown expires and multiple workers arrive concurrently, a naive check-then-probe allows 10+ simultaneous probes to hammer the recovering seat at once.

1. Use an **atomic conditional claim** (for example `flock` or atomic `rename`/`O_CREAT|O_EXCL` probe lease) that issues a monotonic `fencing_token` to **exactly one** recovery prober.
2. All concurrent callers arriving while a half-open probe is in flight stay coalesced behind the probe lease instead of launching duplicate probes.
3. When the prober finishes, compare its `fencing_token` against the current state before closing or re-opening the circuit so a slow, stale probe can never overwrite a newer state transition.

## 5. Detect refusal storms and attribution gaps in audit telemetry

Add two exact-integer health checks to your orchestration audit script (evaluating exact ratios before any rounding, and reporting both the capped window and full directory totals so denominator drift never hides storms):

1. **`refusal_storm`:** Flag whenever `valid_runs >= 20` AND `4 * refused_runs > valid_runs` (`> 25%` refusal rate). Break down refusals by seat/CLI so one broken backend (`98%` of refusals) stands out immediately.
2. **`receipt_model_gap`:** Flag whenever `10 * unknown_model_runs > denominator` (`> 10%` unattributed models).
   - Inspect whether missing `observed_model` entries are simply pre-launch `status == "refused"` records versus actually dispatched runs lacking attribution.
   - Fold refusal-only missing-model counts into `refusal_storm` when one root cause accounts for `>= 90%` of the gap, while alerting loudly if **any** dispatched `ok` run lacks `observed_model`.
3. **Test with negative controls:** Prove with hermetic tests that (a) a quota-exhausted seat coalesces 20 rapid calls into 1 open-window counter, (b) concurrent half-open arrivals permit only 1 probe under a fencing token, (c) a config-hash mismatch stays closed until the generation changes, and (d) `observed_model` is never backfilled from `requested_model`.

## Never

- Never backfill `observed_model` from `requested_model` when execution was refused or returned no model identifier.
- Never allow an agent fleet to retry a `429` quota-exhausted or exit-`78` misconfigured seat on every tick.
- Never allow concurrent half-open recovery probes without an atomic claim and fencing token.
- Never accept `VERIFIED` from a receipt whose `observed_model` is missing, `"unknown"`, or in the same family as the builder.
- Never report telemetry percentages without stating the exact denominator (capped sample vs full window).

## When to use

- Running a multi-agent orchestrator, worker pool, or scheduled router across multiple LLM providers or CLI backends.
- Investigating why an agent fleet logged hundreds of refused runs, high `"unknown"` model rates, or repeated `429` / exit-`78` failures.
- Hardening circuit-breaker recovery logic against concurrent probe storms.

## How to use

1. Copy the `refusal-storm-circuit-breaker` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `refusal-storm-circuit-breaker` skill by name.
3. Example prompts:
   - "Use the refusal-storm-circuit-breaker skill to audit our multi-model dispatcher receipts for refusal storms and missing observed_model attribution, then add coalescing and fenced half-open probes."
   - "Review our LLM router's retry logic with refusal-storm-circuit-breaker so quota 429s, exit-78 binary mismatches, and transient 5xx faults each have distinct circuit states and negative-control tests."
