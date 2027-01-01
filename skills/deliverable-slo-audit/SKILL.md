---
name: deliverable-slo-audit
description: Classify every deliverable as live-working, degraded, owner-held, or unwired using read-only live probes and end-to-end wiring checks; never count reports, exit-0 wrappers, or stale artifacts as passing.
---

# Deliverable SLO Audit

Reports, status posts, and exit-0 wrappers are not working deliverables. Measure every product, endpoint, scheduler, client config, index, and output pipeline from raw live evidence.

## When to use

- Before status reports, release closeouts, uptime reviews, or on-call handoffs.
- When high-level monitors are green but users report a feature is missing or broken.
- When one system spans endpoints, scheduled jobs, multiple client configs, indexes, and generated artifacts with no single source of truth.

## How to use

1. **Declare the scope and SLO.** List each measured item and define what "working" means from the consumer's point of view.
2. **Classify each item into exactly one state.** Do not create an "unknown" bucket that passes.
   - `LIVE-WORKING`: a live probe confirms the expected response, fresh schema-valid data, and zero open integrity issues.
   - `WIRED-DEGRADED`: the component exists but fails a live check such as non-success response, degraded or empty payload, stale data, unobserved scheduler, unreconciled job, or open issue.
   - `OWNER-HELD`: a verified, nonexpired owner hold or safe no-spend guard is present and independently checked.
   - `UNWIRED`: missing config, zero configured clients, absent artifact, or an unshipped report with no live consumer.
3. **Probe live, read-only.** Use a read-only probe that does not mutate stores, stage records, or bypass access controls. Capture response status, content markers, freshness, schema validity, and job receipts.
4. **Check the whole wiring path.** For each item verify the endpoint, scheduler, client configuration, index freshness, and output artifact. Distinguish "config exists" from "live transport works".
5. **Handle partial configs and fail-closed states.** Treat empty configs, disabled entries, malformed addresses, unobserved jobs, and stale or corrupt indexes as failing, not passing.
6. **Compute the SLO.** Count only `LIVE-WORKING` in the numerator and all non-owner-held items in the denominator. Report owner-held items separately.
7. **Re-run in strict mode for gates.** Exit nonzero when the ungated SLO falls below target or any required pillar cannot be verified.
8. **Record evidence.** Save raw command output, timestamps, item states, and the exact scope measured.

## Never

- Never count unknown, stale, empty, or unwired items as passing.
- Never let an exit-0 wrapper or written report substitute for a live probe.
- Never bypass authentication, rate limits, or access controls during the audit.
- Never mutate live stores or stage records just to make a check pass.
