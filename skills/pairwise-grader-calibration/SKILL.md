---
name: pairwise-grader-calibration
description: Test an automated grader against pairs where you already know which output is better, report agreement with its uncertainty and every inversion, and refuse changes that loosen locked pass thresholds.
---

# Pairwise grader calibration

An automated score is useful only if it ranks outputs the way you would. Before a rubric, judge model or scoring script gates anything, check that it prefers the better of two outputs, and do not let "calibration" become a way to lower the bar.

## 1. Collect preference pairs

Each pair holds one output you judge good and one you judge bad for the same task.

- Take them from real outputs where you can, and include close calls, not only obvious ones.
- Decide the labels before seeing the grader's scores.
- Add a weight if several people voted on a pair (for example, the number who agreed). Weights must be positive finite numbers.
- Record a short note on why the good one is better.
- Keep secrets and private data out of the file.

## 2. Score both sides

Run the grader on each output separately, with the same settings. Reject a missing or non-numeric score instead of treating it as zero.

## 3. Measure agreement

For each pair:

| Result | Credit |
|---|---|
| good scored higher | 1 |
| tie | 0.5 |
| bad scored higher (an **inversion**) | 0 |

Report all of these:

- weighted agreement: weighted credit divided by total weight;
- strict accuracy: the share of pairs where the good one scored strictly higher;
- the number of ties;
- each inversion with its two scores, margin and note;
- a 95 percent interval: resample the pairs with replacement a few hundred times with a fixed seed, recompute weighted agreement on each resample, and take the 2.5th and 97.5th percentiles.

With fewer than 30 pairs, label the result a small sample. Read the interval, not just the point value: 0.5 is what guessing would give.

## 4. Fix the grader from its inversions

Read the inversions one by one. For each, decide whether the label was wrong, the rubric misses something, or the grader rewards a surface feature such as length or confident tone. Change the rubric or scorer, then rescore.

Hold some pairs back and do not look at them while editing. Report agreement on those separately; improvement only on the pairs you tuned against proves little.

## 5. Lock the thresholds

Calibration may change how the grader scores. It may not quietly change what counts as passing.

Write down each locked threshold with its direction: **higher is stricter** (accuracy, quality score) or **lower is stricter** (latency, cost, error rate). Keep that file where the agent doing the tuning cannot edit it.

Check any proposed threshold set before accepting it, and refuse it if:

- a locked metric is missing, or the proposal is empty;
- a value moved in the weaker direction;
- a metric has no declared direction;
- two names differ only by letter case;
- a value is not a finite number.

Tightening a threshold is allowed. Loosening one is a separate decision for the person who owns the gate, with its own stated reason.

## 6. Test the check itself

Try a lowered floor, a raised latency ceiling, a dropped metric, an empty proposal and a re-capitalised metric name. Every one must be refused, and one unchanged or stricter proposal must pass. Also feed the agreement step a deliberately reversed pair and confirm it shows up as an inversion.

## 7. State the result

Give the pair count, agreement with its interval, held-out agreement, remaining inversions and the threshold check. If the interval is wide or inversions cluster in one kind of task, say the grader is not ready to gate that kind.

## When to use

- Before an LLM judge or rubric score is allowed to accept, reject or promote work.
- After changing the judge model or rubric wording.
- When an agent that is tuning an evaluator proposes new pass marks.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `pairwise-grader-calibration` skill by name.

Example prompts:
- "Use pairwise-grader-calibration to test our summary judge on these 40 labelled pairs and show every inversion."
- "Use pairwise-grader-calibration to check this proposed threshold change against our locked values."
