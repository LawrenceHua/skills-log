---
name: production-first-red-ci-triage
description: When a web project's build or monitor turns red, probe production directly, separate runner trouble, stale tests, real code defects and outages, and take only the action that class allows.
---

# Production-first red CI triage

A red check does not tell you whether users are affected. It may be a sick runner, a test asserting text a redesign removed, a real defect that has not shipped, or an outage. Calling every red an outage wastes attention. Calling a real outage "test drift" hides it.

## 1. Read the right runs

Judge each workflow by its newest run on the main branch, not by the newest red anywhere.

```bash
gh run list -R <owner>/<repo> --branch main -L 30 \
  --json workflowName,conclusion,createdAt,headSha,databaseId
gh run view <run-id> -R <owner>/<repo> --log-failed | tail -n 80
```

## 2. Probe production yourself

```bash
for path in / /health /<key-page>; do
  curl -sL -o /dev/null -w "$path %{http_code}\n" --max-time 15 "https://<site>$path"
done
```

- Compare the served version, if the app exposes one, with the commit you expect to be live.
- Check the bare domain and the `www` host separately. They can serve different builds and certificates.
- A status code proves only that something answered. For key journeys, check expected content, using a real browser if the page renders on the client.

## 3. Classify

| Class | Evidence required | Allowed action |
|---|---|---|
| Runner or network | Lost or offline runner, connection reset, name lookup failure, exhausted external quota, and no assertion, lint or compile error | One rerun if the fault looks transient. Otherwise, including exhausted quota, hand to whoever runs CI |
| Test drift | A deterministic assertion fails on text or a selector the live page no longer has, a recent change explains it, and production checks pass | A draft pull request that changes only the tests, linked to that change |
| Code defect | Type, syntax, build, contract or security check fails on current code | Fix on a branch. Do not rerun |
| Production | Health check fails, key pages return errors, the wrong version is live, or the journey is broken in a browser | Raise an urgent incident with the failing address and response |

To test for drift, fetch the live page and search for what the test expects. A miss on a working page points to drift. If the page builds that content in the browser, inspect the rendered page before concluding.

If evidence fits two classes, treat it as the more serious one until a check rules it out.

## 4. Rerun at most once

1. Confirm from your own record that this run has not been rerun.
2. Rerun only the failed jobs: `gh run rerun <run-id> -R <owner>/<repo> --failed`.
3. Record the run id, matched error text and time at once.
4. Check the result afterwards with `gh run view <run-id> -R <owner>/<repo> --json status,conclusion,headSha`.

An accepted rerun request is not a pass. A second failure ends the retries. Reclassify it as needing investigation and quote the failing step and a short error tail.

## 5. Before opening a change

- Look for an existing draft pull request for the same failure.
- Confirm you are editing the test directory the workflow really runs. Repositories can keep stale copies.

## Never

- Never declare an outage from a red check alone.
- Never delete or loosen a test so it passes against a broken page.
- Never push to main, redeploy or roll back without authority for that action.
- Never label an assertion or compile failure as a runner problem.

## When to use

- A nightly journey test, uptime monitor or main-branch build is red.
- Someone asks whether the site is actually down.
- An agent is about to rerun or "fix" a failing check.

## How to use

1. Copy the `production-first-red-ci-triage` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the production-first-red-ci-triage skill on last night's failed run. Tell me first whether users are affected."
   - "Use production-first-red-ci-triage to classify every red workflow on main and propose only the action each class allows."
