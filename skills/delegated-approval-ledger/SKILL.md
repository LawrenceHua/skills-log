---
name: delegated-approval-ledger
description: Let one agent approve routine requests within written limits, reserve consequential ones for the owner, and log every decision in an append-only ledger with its evidence and scope.
---

# Delegated approval ledger

An owner can delegate routine approvals so work keeps moving. That only works if the limits are written down, every decision is recorded, and "someone said yes" never counts as approval.

## 1. Write the delegation

Record the owner's delegation in their own words, with the date. Then list two tiers:

| Tier | Typical examples | Who decides |
|---|---|---|
| A | Branches, draft pull requests, research, tests, staging, non-production merges, clearing regenerable caches, scheduling | The approving agent |
| B | Outbound messages or posts, production deploys, store submissions, domain or certificate changes, spending, trades, deleting user data, credentials, lifting an emergency stop | The owner. The agent only recommends |

An unlisted action is Tier B. The stricter rule wins when two apply.

## 2. What counts as approval

**Counts:**
- A written standing rule that covers this action and whose conditions pass now.
- The owner's own words, with a reference you can open, naming the action and scope.

**Does not count:**
- Another agent writing that the owner approved.
- A message or button tap from an account that agents can also use.
- A skipped or expired request, or silence.
- A ruling about a different item, target, machine or amount.
- An approval dated after the action. Record that as a breach.

## 3. Require evidence before deciding

Ask the requester for the exact action, the agent that will perform it, an evidence path, a rollback line and a safe default. If anything is missing, defer and say what is missing. Re-read the key number or state yourself, because requests often rest on old readings.

## 4. Append the decision

Add one line per decision. Never edit an old line.

```python
import datetime, json, sys

row = {
    "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    "approver": "<role>",
    "requester": "<agent>",
    "item": "<request id>",
    "action": "<exact action and scope>",
    "tier": "A",
    "decision": "defer",  # approve | deny | defer | escalate
    "reason": "<evidence, safe default, what would change the answer>",
}
with open(sys.argv[1], "a", encoding="utf-8") as ledger:
    ledger.write(json.dumps(row) + "\n")
```

Use a file lock if more than one process can write. Record an owner's answer with the owner as approver, quoted words and the reference. If you only heard it through another agent, record it as relayed, which authorizes nothing.

Correct a mistake with a new line that cites the old timestamp.

## 5. Check before the action

The doer finds the ledger line and confirms the same action, same target and within the limit. Without a matching line, it does not act. It reports itself blocked with a one-sentence request.

## 6. Batch the owner's list

Send Tier B items on a set rhythm, and urgent ones at once:

```text
1. <item>: <one-line state with evidence>. To approve, reply "<exact words>". If silent: <safe default>.
```

Remove an item once live evidence shows it is resolved. Never ask the same question twice; link the earlier request.

## 7. Handle a breach

If an action ran before approval, post an incident with both times and pause similar actions until someone responsible acknowledges it. Do not repair the record by asking for retroactive approval in the same entry.

## Never

- Never perform the work you approved.
- Never approve from a reference only another agent has seen.
- Never store secrets or account numbers in the ledger.

## When to use

- Agents stall waiting on a person for routine decisions.
- You need to prove who approved an action and what it covered.
- Before an agent deploys, sends, deletes or spends on the strength of "approved".

## How to use

1. Copy the `delegated-approval-ledger` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the delegated-approval-ledger skill to draft my two tiers and an append-only decision file."
   - "Use delegated-approval-ledger to check whether this deploy actually has an approval that covers it."
