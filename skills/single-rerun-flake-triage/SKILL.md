---
name: single-rerun-flake-triage
description: Classify a red CI run as a transient runner or network flake, a stale test, or a real code defect, then allow at most one tracked rerun per run ID and confirm recovery from an independent probe.
---

# Single-rerun flake triage

A blind rerun loop hides flaky regressions and burns runner capacity. A red run is either infrastructure noise, a test that went stale, or a real defect. Only the first may be rerun, only once, and a rerun that was accepted proves nothing until the run finishes green on the exact commit.

## Method

### 1. Read the evidence before touching the run
Pull the run's metadata and the failed-step log tail, not the summary:
- run status, conclusion, head commit and job list
- the last ~80 lines of the failed step's log
- current runner health or load if you have a way to read it

### 2. Put the run in exactly one class

| Class | Required evidence | Allowed action |
|---|---|---|
| `RUNNER_OR_INFRA` | The failed step shows a transient transport or runner failure (connection reset, DNS failure, timeout reaching a package registry, socket hang up, runner lost, an isolated timeout while the host was visibly loaded) AND no assertion, compile, lint or type errors anywhere in the log | One rerun of the failed jobs, tracked |
| `TEST_DRIFT` | A deterministic assertion fails because a fixture, date, snapshot or UI copy went stale, while the live service is healthy | Open a tests-only change; do not rerun |
| `CODE_REAL` | Syntax, type or build error, failed contract or unit assertion, failed security gate, missing file | Fix the code on a branch; never call it infra |

If the log supports two classes, take the stricter one. If you cannot tell, the class is `NEEDS_INVESTIGATION` and nothing is rerun.

### 3. Rerun at most once per run ID, with state
1. Keep a small state file (permissions restricted to the owner) mapping run ID to rerun count.
2. Confirm the run ID has zero prior reruns. If it has one or more, stop with `REFUSED_MAX_RERUNS`.
3. If the outside network looks degraded, cap concurrent calls to the CI provider and back off with jitter; do not hammer it.
4. Rerun only the failed jobs, not the whole workflow.
5. Immediately record run ID, repository, matched error signature and a UTC timestamp.

### 4. Probe recovery independently
A rerun request returning success only means the provider accepted it. Before saying "recovered":
- re-read the run until it has a final conclusion
- confirm that conclusion is success on the **exact head commit** you care about
- if your setup has a separate verification command for a pushed commit, run it and quote its output

### 5. Escalate when the single rerun fails
Stop retrying. Reclassify as `NEEDS_INVESTIGATION` (chronic runner problem or a genuinely intermittent bug). Put the exact failing step name and a bounded stderr tail in the handoff.

## Never
- Never rerun a run ID more than once.
- Never classify an assertion, lint, type or build failure as infrastructure.
- Never rerun in a repository outside the scope you were given.
- Never create a new runner to work around a slow one.
- Never claim green before a final success conclusion on the exact commit.

## When to use
- A scheduled or push-triggered run went red and you suspect a flake.
- A bot or agent is rerunning failed jobs and you need a cap with an audit trail.
- Writing the policy for who may rerun what, and how often.

## How to use
1. Copy the `single-rerun-flake-triage` folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.

Example prompts:
- "Use single-rerun-flake-triage on the failed run for this branch: classify it and tell me whether a rerun is allowed."
- "Use single-rerun-flake-triage to design the state file and rules for a bot that reruns flaky CI jobs at most once."
