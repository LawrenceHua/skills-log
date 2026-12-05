---
name: signal-noise-dispatch-gate
description: Classify every task, alert or queue item as signal, bounded noise or drain-noise before dispatching an agent, keep at least 80 percent of effort on signal, and report drift honestly.
---

# Signal-noise dispatch gate

An agent fleet collapses into context burn and alert fatigue unless noise is removed before work is dispatched. This gate takes three lines to run and is applied right after you have clarified what a task really needs.

## The three-line gate
Before dispatching or executing any non-trivial work, write:

1. **Class**
   - `SIGNAL` (the 80 percent lane): directly advances one of your named priorities with a concrete deliverable.
   - `BOUNDED_NOISE` (at most 20 percent): unavoidable upkeep, strictly time-boxed and batched.
   - `DRAIN_NOISE` (0 percent): silence, drop or defer to a quiet log. **Do not dispatch an agent.**
2. **Domain filter:** apply your own thresholds, for example a minimum pay rate for paid leads, a user-visible outcome for product work, a cheaper deterministic or local option checked first, and a hard-blocker list (disk, expiring certificates, security, real outages).
3. **Ratio check:** confirm the session or batch stays at least 80 percent signal, at most 20 percent bounded noise and none draining. Lead the response with the top signals and write the suppressed noise to a quiet log.

## Choose your priority pillars
Pick three to five and write them down once. A typical set:
- revenue or cashflow
- shipping something users can touch
- cost sovereignty (cheaper or local options first)
- hard safety and blockers

Each pillar gets two lists: what counts as signal, and what counts as drain (duplicate status echoes, cosmetic churn, vanity counts, explained halts, routine green heartbeats, conversational acknowledgements).

## Brief contract
Every non-trivial agent brief carries:
```
SIGNAL BUCKET:    SIGNAL | BOUNDED_NOISE
SIGNAL PILLAR:    <one of your pillars>
EXPECTED OUTCOME: a concrete measurable deliverable
CHEAPER-OPTION CHECK: deterministic script or local model considered first
NOISE CAP:        at least 80 percent signal, at most 20 percent bounded noise
```
A brief missing a pillar or an outcome is not dispatched.

## Never
- Never spend paid model calls to classify or drain noise; use plain rules.
- Never drain a genuine hard blocker (security leak, low disk, expiring certificate, real outage) as noise.
- Never dispatch an agent on a `DRAIN_NOISE` brief.
- Never relabel chatter as signal to make the ratio look healthy. Report the drift and fix the noise source.

## When to use
- Triaging a queue, inbox, alert stream or overnight wave.
- Writing agent briefs and wanting each one tied to an outcome.
- A fleet is busy but little ships.

## How to use
1. Copy the `signal-noise-dispatch-gate` folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name and give it your priority pillars.

Example prompts:
- "Use signal-noise-dispatch-gate on this backlog: label each item and tell me which to dispatch, batch or drop."
- "Use signal-noise-dispatch-gate to rewrite these five agent briefs so each names a pillar, an outcome and a noise cap."
