---
name: default-deny-merge-gate
description: Decide whether an agent may merge a pull request or cut a release by default refusing, then allowing only when a written authorization, green checks at the exact head commit, a head-bound review and a stated rollback all hold.
---

# Default-deny merge gate

The default answer to "may I merge this?" is **no**. An agent leaves the pull request as a draft and routes a decision to a person. A merge or release happens only when every condition below is true at the same moment, for the same commit.

## 1. Find the written authorization

Look for the rule that lets this agent merge in this repository: a standing approval file, a policy document, or the owner's own message. Read it; do not edit it.

- If your setup has a policy evaluator, run it read-only for the action (`pr.merge`), the repository and the environment, and note which result it returns: allowed with a rule id, allowed-but-predicates-failed (fix and retry), or not covered (ask).
- A rule must name this repository, this branch and this action. A rule for one repository does not cover another, and a rule for staging does not cover production.
- If no written rule applies, skip to section 4.

## 2. The stricter rule wins

Even when a rule allows the merge, stop if any of these is stricter:

- A policy that requires a typed human yes for posting, spending, sending or deleting.
- A lane charter, runbook or contributing guide that limits the agent to review only.
- A hold file, freeze notice or dated hold in an approvals log.
- A protected production branch the rule does not name.

## 3. Merge preconditions (all, at one commit)

1. Read the state: `gh pr view <n> --json headRefOid,mergeable,reviewDecision,statusCheckRollup,isDraft` (or your host's equivalent). Record the head commit id.
2. **Checks green at that head commit**, none pending.
3. **Security review bound to that same commit** when the change touches authentication, payments, outbound fetches, secrets or infrastructure. A new head commit voids the earlier pass.
4. **The approval is first-hand.** It is the owner's own words or an approvals-log entry with a reference. An agent relaying "the owner said it is fine" does not count.
5. **A rollback is written down** (previous release tag, image or commit, and the command to return to it).
6. You are merging the commit you reviewed, not a newer one.

## 4. If not allowed: route a decision

Leave the pull request in draft. Write one decision card containing: repository, pull request, head commit (short id), what changes, check results, review verdict, risk, rollback, and the authorization result line. Deliver it to the owner's decision channel, and log that you did.

## 5. After an allowed merge

Prove it landed, from outside the merge tool:

- The merge commit appears on the base branch.
- The deployed service's version endpoint reports the new commit.
- One smoke check passes.
- Write an audit line naming the authorization rule used.

Until those three hold, the state is "code shipped, not verified".

## Never

- Never edit, re-sign or invent authorizations to make a merge pass.
- Never force-push, rewrite history or bypass branch protection.
- Never merge on a relayed approval.
- Never merge a different commit than the one reviewed and checked.
- Never treat "checks passed earlier" as passing now; re-read at merge time.

## When to use

- An agent is about to merge, enable auto-merge, tag a release or deploy from a pull request.
- You are reviewing an agent's merge or release procedure.
- You need a decision card template for approving a pull request.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `default-deny-merge-gate` skill by name.

Example prompts:

- "Use default-deny-merge-gate on pull request 42: tell me whether you may merge, and if not, write the decision card."
- "Use default-deny-merge-gate to audit our agent's release steps for places where an approval could be relayed or a stale review could apply."
