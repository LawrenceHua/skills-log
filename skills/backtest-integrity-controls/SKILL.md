---
name: backtest-integrity-controls
description: Test whether a backtest or time-series result is real with a locked evaluator, purged chronological splits, cost floors, lookahead and shuffle controls, and shadow-only promotion.
---

# Backtest integrity controls

A strategy or forecast that looks good on the data it was shaped on often fails on data it has not seen. An agent that can edit both the model and the scorer will find a way to look good. This is a research hygiene method, not financial advice.

## 1. Data

- Record the source and a hash of every cached dataset.
- Cross-check overlapping values against a second store, opened read-only, and exclude test fixtures.
- Fail on empty series, non-finite or non-positive values, impossible ranges (high below low), unsorted or duplicate timestamps.

## 2. Evaluator

- Make the evaluation script read-only, record its hash and verify the hash before every run.
- Split by time: train, validation and an untouched held-out period, with a gap between them at least as long as the longest label or holding horizon.
- Decide on information available before the action, and execute at the next available price.
- Enforce minimum trading costs, slippage and gap penalties inside the evaluator. Refuse a zero-cost run.
- Compare against simple benchmarks: buy-and-hold, your current baseline and a version that avoids names chosen with hindsight.

## 3. Negative controls the evaluator must pass

1. **Lookahead:** change data after a cutoff sharply upward, then downward. Every decision up to the cutoff must be identical. Confirm the test catches a deliberately cheating model.
2. **Cost cheat:** a run with costs set to zero is refused.
3. **Shuffle null:** shuffle returns across several seeds. The apparent edge should disappear. If it survives, suspect a leak.
4. **Bad input:** empty and non-finite series fail loudly.

## 4. Promotion

Fix thresholds before looking at results. For example:

| Held-out result | Verdict |
|---|---|
| Drawdown worsens beyond a small tolerance | reject |
| Gain in return per unit of risk is below the floor | keep baseline |
| Validation result regresses | reject |
| All pass | propose to a person; apply nothing automatically |

Never tune on the held-out period. Once you have looked and changed something, it is no longer held out. Run a forward shadow period before real use, and keep the research process unable to place orders or change limits.

## 5. Report what you do not know

State survivorship bias, held-out length, scale assumptions, liquidity assumptions and any difference between simulated and real fill behavior. Report a failed held-out test as plainly as a pass. If live results differ, inspect execution (stale quotes, tight limits, cancellations, stuck halt flags) before tuning the model.

## When to use

- Reviewing a trading backtest, demand forecast or any time-ordered model.
- Letting an agent tune parameters against historical data.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `backtest-integrity-controls` skill by name.

Example prompts:
- "Use backtest-integrity-controls to add the lookahead and shuffle controls to my evaluator and show that the lookahead test catches a cheating signal."
- "Use backtest-integrity-controls to review these results and tell me whether anything justifies promotion."
