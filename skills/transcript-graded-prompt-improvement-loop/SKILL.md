---
name: transcript-graded-prompt-improvement-loop
description: Catch quality regressions in a conversational AI product by grading real transcripts against a written spec and rubric, then proposing small prompt-only fixes as pull requests that pass strict gates and a human merge decision.
---

# Transcript-graded prompt improvement loop

A closed loop for any product whose behavior is steered by prompt files: grade real conversations, find the worst ones, propose a minimal prompt edit as a pull request, and let gates and a person decide. It works for voice, SMS and chat products.

## Preconditions (skip the loop if any is missing)

- **A written spec.** You cannot score what you cannot specify. The minimum is a one-line purpose, three to seven hard rules the AI must never break, and a definition of a good outcome.
- **Transcripts** that record who said what, the AI's closing summary, and the user's outcome (success, abandon, error).
- **Prompts stored as separate files**, not strings buried in code, so a change is a clean diff.
- **A small recurring budget** for grading calls.

## Steps

1. **Define the transcript shape** for your product: the file or table, and the fields above.
2. **Score each conversation on 5 to 6 dimensions**, with rule compliance weighted double because it is correctness:
   - rule compliance (any hard rule broken?)
   - warmth (sounds human, no robot phrases)
   - specificity (uses the actual context, not generic filler)
   - conciseness (short turns, no announce-then-ask)
   - listening (does not talk over, repeat or pre-empt) for voice; for chat, swap in response timing and recovery when the user is unclear
   - a product-specific "signature" dimension
3. **Choose a trigger.** Preferred: a detached hook that fires when a conversation ends and can never block production. Fallback: a batch every couple of hours that scores the last day and proposes a fix for only the worst one.
4. **Cap spend hard.** Set a per-session ceiling with a halt threshold slightly below it, and reset it on a schedule. Log every grading call's cost.
5. **Propose, do not apply.** The improver writes a minimal prompt edit on a branch and opens a pull request that cites the transcript, the failed dimension and the rule broken. It is idempotent: the same conversation id never opens a second pull request.
6. **Gate the pull request.** All of these must hold before any merge:
   - the branch name matches the improver's prefix
   - the diff touches only prompt files
   - the diff is small (for example, under 50 changed lines)
   - an independent multi-model review is present, with no model skipped or errored, and agrees
   - no failing or cancelled status checks
   - a privacy and brand scan is clean
7. **Keep the merge human-gated by default.** Automatic merging is a later, opt-in step, and only after the gates above have held for a while. On merge, reload the service so the new prompt takes effect, and keep one command ready to revert.
8. **Replay the original bug** against the new prompt before calling it fixed.

## Metrics to watch weekly

| Metric | Healthy direction |
|---|---|
| Mean composite score | up |
| Share of conversations scoring "great" | up |
| Regressions caught by replay | low and stable |
| Pull requests opened vs merged | merged share high |
| Spend per accepted improvement | low |
| Minutes from conversation end to pull request | short |

If the mean plateaus while pull requests sit unmerged, the bottleneck is review, not proposal. If it drops sharply after a merge, revert that merge first and diagnose second.

## Failure modes

- **Duplicate pull requests:** the seen-id state was wiped; restore it from the proposals log.
- **Budget stuck halted:** reset the session state deliberately, never by editing the cap.
- **Everything scores top marks or bottom marks:** the rubric is too loose or too harsh; fix the rubric, not the threshold in isolation.
- **Review never runs:** check that the repository's automation is enabled at the account level.
- **A merged prompt breaks real use:** revert, add the failing transcript to the replay set, then retry.

## When to use

- A product's prompts are edited by hand and nobody notices regressions until a user complains.
- A single bad conversation report should become a tested fix quickly.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `transcript-graded-prompt-improvement-loop` skill by name.

Example prompts:

- "Use transcript-graded-prompt-improvement-loop to design the rubric, budget cap and pull-request gates for our support chatbot."
- "Use transcript-graded-prompt-improvement-loop to turn this complaint transcript into a replayable regression case and a minimal prompt-fix proposal."
