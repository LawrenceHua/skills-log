---
name: generative-sampling-variance
description: Compare prompts or settings for a generative image, video, audio or text model with several draws per variant, so ordinary sampling spread is not mistaken for an improvement.
---

# Generative sampling variance

A generative model returns a sample. Two runs with the same prompt and settings can differ as much as two differently worded prompts. If you change the prompt, generate once and see a better result, you have not learned that the change helped. Repeating this can burn a budget on a chain of "improvements" that are all scatter.

## 1. Check the instrument first

1. Pick the measurement before generating: a script, a rubric or a blinded human rating. Name the pass bar.
2. Score the same output twice. If the score moves, fix the measurement before blaming the model.
3. If possible, have a second reviewer or process reproduce a few scores.

Only after the instrument repeats can the spread between outputs be read as sampling.

## 2. Measure the noise floor

1. Take the current prompt and settings, unchanged.
2. Generate 3 to 5 draws.
3. Record every score, the median and the range. This is how much "nothing changed" looks like.

If a seed can be fixed, note it. A fixed seed makes one run repeatable; it does not show how a prompt behaves across seeds.

## 3. Price the comparison before running it

- Cost = variants x draws per variant x cost per draw.
- If the budget cannot cover at least 3 draws for each variant, do not run the comparison. Make the choice on other grounds and say it is untested.

## 4. Compare

1. Change one thing between variants.
2. Generate the same number of draws for each, with the same settings.
3. Score them without looking at which variant produced which, where a person is judging.
4. Compare medians, and show the ranges beside them.
5. If the ranges overlap heavily, report "no difference found at this sample size". Do not pick the variant holding the single best output as the winning prompt.

Three to five draws is a screening minimum, not statistical proof. Use more when the decision is expensive to reverse.

## 5. Know when to stop rewording

If identical input already produces results from clearly failing to clearly passing, and rewording moves the median no more than that spread, wording is not the lever. Change something larger: the task design, how the work is broken down, the input material or the model.

## 6. Receipt

For each variant keep: prompt text or its hash, model and version, settings, seed if any, number of draws (`n`), every score, median, range and total cost. A score with no `n` describes one output, not a prompt.

## Wording rules

- One draw: "one draw scored X". Never "the prompt works".
- You predicted the improvement and one output agrees: that is an observation, not a verification.
- A trend across single draws of successive edits is not a trend.

Choosing the best single output to ship is fine. Concluding that its prompt is better is not.

## When to use

- You are iterating on a prompt for a model whose output varies run to run.
- Someone says a wording change fixed or broke quality after one generation.
- You are about to spend money comparing prompts, settings or model tiers.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `generative-sampling-variance` skill by name.

Example prompts:
- "Use generative-sampling-variance: I want to compare these two video prompts. Price the experiment before generating anything."
- "Use generative-sampling-variance to audit my last six prompt revisions and tell me which conclusions have enough draws behind them."
