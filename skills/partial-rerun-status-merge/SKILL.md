---
name: partial-rerun-status-merge
description: Merge a targeted re-check into a multi-surface status report so a passing rerun never hides an untouched failure or a stale result.
---

# Partial-Rerun Status Merge

A suite checks many surfaces (sites, services, pages, devices). One fails, you fix it and re-run only that one. A naive writer then replaces the whole report with a one-row report that is all green, or bumps the report's single timestamp so old results look new. Both turn a dashboard green without the checks having run.

## Method

1. **Keep a registry of expected surfaces.** The report is judged against this list, not against whatever rows happen to be in the file.
2. **Stamp each row, not just the report.** Every row holds its surface id, status, evidence pointer and its own `checked_at` in UTC.
3. **Merge under an exclusive lock.** Lock, read the current report, replace only the rows that ran, and leave every other row byte-for-byte, including old failures and old timestamps.
4. **Recompute the summary from the rows.** Never carry over or increment old totals. Count passed, failed, stale and never-run.
5. **Write atomically.** Write a temporary file in the same directory, then rename it over the old one. Restrict permissions if the evidence is private.
6. **Refuse corrupt input.** If the existing report does not parse or has the wrong schema, stop with a distinct exit code and leave it alone. Starting fresh would erase known failures.
7. **Apply freshness at read time.** Each surface has a maximum age. A row older than that is `STALE`, not `PASS`. A timestamp more than a few minutes in the future is invalid.
8. **Derive the overall status strictly.** Green only if every registered surface has a row, every row passed and every row is fresh. A missing row is `NEVER_RUN`.
9. **Make consumers use the same rule.** Any summary page or briefing built from the report must apply these freshness and coverage checks, not read a cached overall flag.

## Negative controls

Prove the merge can refuse. In a scratch directory, never against the live report:

- Fail surfaces A and B, fix and re-run only A: overall stays red and B keeps its original timestamp.
- Age one passing row past its limit, re-run a different surface: overall is not green.
- Delete one registered row: overall is not green.
- Feed a truncated report: non-zero exit and the file is unchanged.
- Hand-edit the summary totals to disagree with the rows: the audit fails.
- Run two targeted re-checks at once: both updates survive.

Do not lengthen age limits or drop surfaces from the registry to get a green result. If a surface is retired, remove it as its own recorded change.

## When to use

- A test, probe or audit suite supports running one target at a time.
- A dashboard shows one overall status for several products or services.
- A report went green right after a single targeted fix and you are not sure the rest was checked.

## How to use

Copy this folder to `~/.claude/skills/partial-rerun-status-merge/` for personal use, or `.claude/skills/partial-rerun-status-merge/` inside a project. Then ask Claude Code to use the skill by name.

Example prompts:

- "Use partial-rerun-status-merge to review how our smoke-test script writes its results file."
- "Use partial-rerun-status-merge to add a single-target rerun flag to this health report, with the negative controls."
