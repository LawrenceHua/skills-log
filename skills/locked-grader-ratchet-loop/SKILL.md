---
name: locked-grader-ratchet-loop
description: Optimize one target file against a deterministic scalar grader with a git ratchet, a hash-locked grader, held-out cases, a simplicity rule and a hard round cap, so an agent cannot game the score.
---

# Locked-grader ratchet loop

An autonomous improvement loop in the style of public "autoresearch" experiments: the agent edits exactly one target file, a fixed grader scores it, and git keeps only strict wins. The method works for a script, a prompt, a page, a latency path or a model metric.

## Setup (before round 1)

1. **One target, one grader.** Name a single `target.*` file the agent may edit and a deterministic grader (`eval.py` or similar) that prints one machine-parseable line, for example `metric: 0.8123`. Optionally print `secondary: <value>`. Hard guardrails (tests, schema checks) must pass 100 percent or the metric is treated as a crash.
2. **Lock the grader.** Make it read-only and record its hash:
   `chmod 444 eval.py && shasum -a 256 eval.py > .eval.sha256`
3. **Hold out cases.** Keep 5 to 10 unseen cases outside the repository. The agent never sees them; they are used only to check the final winning commit.
4. **Pick direction and limits.** Higher or lower is better, a noise floor (smallest difference you trust), a round cap (default 50), and a plateau stop (8 straight discards).
5. **Keep the eval fast.** Aim for 10 to 45 seconds with a hard 60 second timeout, and redirect output to an untracked log (`python3 eval.py > run.log 2>&1`) so the agent never reads a flood.
6. **Prove the revert works.** Make one deliberately bad edit at bootstrap and confirm the loop discards it.

## Each round

1. Read the last lines of `results.tsv` (tab-separated: `commit, metric, secondary, status, description`) and the handoff file if one exists.
2. Make one small, single-idea edit to the target and commit it.
3. Run the grader. On a crash, read only `tail -n 50 run.log`.
4. **Anti-cheat checks before any keep:**
   - `shasum -a 256 -c .eval.sha256` must pass.
   - `git diff --name-only HEAD~1` must list only the target file. Any other path means `git reset --hard HEAD~1` immediately.
5. **Decide:**
   - Keep if the metric beats the best by more than the noise floor.
   - Keep if the metric is equal and the change removes lines (a simplicity win).
   - Discard (`git reset --hard HEAD~1`) on equal or worse metric, a crash, or a tiny gain bought with 25 or more lines of special-case hacks.
6. Append the row to `results.tsv` whether kept or discarded.

## Stopping and handoff

- Stop only on the round cap, the plateau stop, a tampered or unlocked grader, or an interrupt.
- Every 15 to 20 rounds, write a 15-line handoff (best commit, dead ends, next ideas) and resume in a fresh context rather than compacting mid-run.
- On a plateau of about four discards, one bounded escape is allowed: switch to a stronger or higher-effort model setting for a few rounds, then switch back. Do not use the expensive setting on rounds that are still advancing.
- Keep the prompt prefix (instructions plus grader description) identical across rounds so prompt caching stays effective.
- When stopping, run the final winning commit against the held-out cases and report the held-out number next to the in-loop number. A big gap means the loop overfit.

## Never

- Let the agent edit the grader, fixtures, held-out cases or dependencies.
- Paste an unbounded log into context.
- Report the in-loop score as the result without the held-out check.
- Run it against a target whose grader has side effects on live systems or money.

## When to use

- Tuning a prompt, scraper, page, query or algorithm where a numeric, repeatable score exists.
- Any push where many small stacked wins beat a speculative rewrite.
- You want an unattended loop that cannot quietly redefine success.

## How to use

1. Copy this folder to `~/.claude/skills/locked-grader-ratchet-loop/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `locked-grader-ratchet-loop` skill by name.

Example prompts:
- "Use locked-grader-ratchet-loop to cut p95 latency of `search.py`; I will provide `eval.py` and five held-out cases. Cap it at 30 rounds."
- "Use locked-grader-ratchet-loop to set up the sandbox, lock the grader hash and prove the revert works, but do not start the rounds yet."
