---
name: classifier-model-admission-gate
description: Decide whether a small fast classifier model belongs in a feature, using five ordered gates (deterministic code first, bounded label count, context size and modality fit, calibrated abstention with real latency savings, and a three-way holdout benchmark) before it ships.
---

# Classifier model admission gate

A small decision model (an encoder that outputs one typed label with a calibrated probability in a few milliseconds) is powerful inside a narrow zone and harmful outside it. Do not guess. Apply these gates in order and stop at the first refusal.

## Gate 1: deterministic first

Can exact code solve it: a regex, a query, a schema check, a hash match, a policy table, threshold arithmetic? If yes, **do not use a model**. Code is faster, free and exactly right. Security fences, authorization rules, privacy floors and expiry invariants must stay deterministic, never probabilistic.

## Gate 2: a small, bounded label space

Compact decision spaces (a yes/no, a score, roughly 2 to 15 choices) are where small classifiers do well. Accuracy typically drops sharply on large label sets such as dozens of intents or fine-grained taxonomies. Treat about 15 classes as a starting heuristic, not a law, and confirm it on your own data. Above that, use retrieval plus a dedicated classifier, or a larger model.

## Gate 3: input size and modality

Small encoders drift on long inputs; treat a few thousand tokens as the practical ceiling until your own test shows otherwise. They are text or structured-state models, not image or spatial detectors. Whole-repository audits belong to a larger model; picture-based judgments belong to a dedicated vision model.

## Gate 4: calibrated uncertainty and real economics

The point of a small model is to settle most inputs cheaply and **escalate the rest**. Check:

- Does it expose an abstain or "cannot decide" output with a calibrated confidence?
- Would routing the bulk of inputs locally in about ten milliseconds save meaningful latency, cost or user friction?
- If the decision runs once a day with no latency pressure, a larger model may already be simpler. Stop here.

## Gate 5: prove it on a holdout

Build a labelled holdout set of roughly 100 to 500 examples for the exact feature. Benchmark three contenders side by side:

- (A) a deterministic heuristic
- (B) the small classifier, zero-shot or fine-tuned on a separate training split
- (C) a frontier general-purpose model

Admit the small classifier only if **all three** hold:

1. calibration error is within your bound (for example, expected calibration error at or below 0.05),
2. the error rate on the examples it does answer (excluding abstentions) is below the product's risk ceiling, and
3. its 95th-percentile latency and cost are strictly better than contender C on the same holdout.

If it only ties the heuristic, ship the heuristic.

## Where it usually fits

- Triage of short messages into a handful of routes (act, skip, ask a person), with abstain escalating to a person or a larger model.
- A fast screen of an agent's summary into grounded, hedged or abstain before spending a minute on a full review.
- Short-string classification such as line-item type, storage location or notification timing, with abstain prompting the user.

## Where it does not

- Anything with a large taxonomy or fine-grained SKU-style identification.
- Image or spatial perception.
- Authorization, privacy, expiry and other rules that must be exact.

## Record the decision

Write the verdict with its evidence: which gate decided it, the holdout size, the three contenders' numbers, the date, and the condition that would reopen it (for example, a new label added or the holdout drifting).

## When to use

- Someone proposes a small or local model for routing, triage or screening.
- You are choosing between a heuristic, a classifier and a large model for a bounded decision.
- You are reviewing a shipped classifier that nobody benchmarked.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `classifier-model-admission-gate` skill by name.

Example prompts:

- "Use classifier-model-admission-gate to decide whether a small local model should route support tickets into six queues, and design the holdout benchmark."
- "Use classifier-model-admission-gate to review this proposal to replace a policy table with a model and tell me which gate it fails."
