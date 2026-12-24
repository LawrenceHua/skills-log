---
name: evidence-backed-agent-status
description: Build an agent status board or roster that shows "working" only when a named executor and a live or fresh piece of evidence back it, with one row per real agent and no duplicate messages.
---

# Evidence-backed agent status

A status board is easy to make look busy. A row is set to "working" when a task is assigned and nobody clears it after the process dies. One agent appears twice under two names. Placeholder personas sit beside real workers. Use these build rules so that every "working" on screen can be traced to work that is running or reported progress within a stated limit.

## 1. Data model

Store observations and derive the status from them. Do not store a `working` boolean that a writer can set directly.

| Field | Meaning |
|---|---|
| `agent_id` | Canonical id, from the alias table |
| `executor` | What is doing the work: a specific process, session or job runner. May be empty |
| `evidence_ref` | A typed pointer: `process`, `session` or `receipt`, plus its key |
| `observed_at` | When the reference was last checked and resolved |

## 2. Resolve evidence

Write one resolver per reference type. Each returns `resolved`, `not_resolved` or `cannot_check`.

| Type | Resolves only when |
|---|---|
| `process` | The process is alive **and** its identity matches what was recorded, for example process id plus start time. A bare id can be reused by an unrelated process |
| `session` | The session exists in the session store, is not closed and had activity within its freshness limit |
| `receipt` | A real execution record for this agent exists, is newer than its freshness limit and does not say the work has finished |

Set freshness limits per type from how often that source normally reports.

A long-lived worker that waits between jobs has a live process even when it is doing nothing. For that kind of worker, a live process shows that it is up, not that it is working. Point `evidence_ref` at the current job's session or receipt instead.

## 3. Derive the status

Test in this order and stop at the first match.

- **working:** `executor` is known and `evidence_ref` resolves now, or within a short cache lifetime.
- **idle:** there is positive evidence that the agent has no current work, such as an empty queue read successfully.
- **unknown:** everything else, including a missing executor, a missing reference, a failed or timed-out check and an unrecognised reference type.

`unknown` is never counted, sorted, coloured or animated as active. An assignment, a claimed task or a message saying "on it" is not evidence. Show the age of the evidence beside the status.

## 4. Canonical identity

1. Keep one explicit alias table that maps every known name to a canonical id.
2. Apply it **before** storage and again before display, so old rows cannot reintroduce a twin.
3. Do not guess merges by string similarity. Put an unmapped name in a review list, outside the active roster.
4. When you add an alias, migrate or re-project the rows already stored under it. Merge the messages that now collide on the unique key in section 5.

## 5. Messages

Deduplicate on canonical agent plus a hash of the normalised text. Define the normalisation once (for example, trim, collapse whitespace and apply Unicode normalisation) and use it at write and read time. Enforce it with a unique key, not only a check in the interface. If an agent can legitimately repeat the same text later, add the source event id or a time window to the key.

## 6. Roster membership

The active roster holds agents with a configured way to run, whether or not they are running now. Personas, templates and role names that nothing can run belong in a separate catalogue, labelled as not running.

## 7. Prove the rules can fail

Seed each case in a test store and assert the result through the same API the board reads.

| Seeded case | Required result |
|---|---|
| Row with no executor but a valid receipt | unknown |
| Row with an executor and no reference | unknown |
| Process that has been killed, once the cache lifetime passes | not working |
| Recorded id now belonging to a different process | unknown |
| Receipt older than its limit | unknown |
| Fresh receipt that says the work finished | not working |
| Long-lived worker that is up with an empty queue | idle |
| Resolver raises an error | unknown |
| Two aliases of one agent | one row |
| Same message stored under both aliases | one message |
| Placeholder persona | absent from the active roster |
| Real running session (positive control) | working |

Then check the live board: stop one real agent that is safe to interrupt and confirm that its row changes within the freshness limit.

## When to use

- Building or reviewing an agent dashboard, roster, presence dot or "active now" list.
- A board shows agents working when nothing is running.
- The same agent or message appears more than once.

## How to use

1. Copy the `evidence-backed-agent-status` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the evidence-backed-agent-status skill to redesign how our roster decides who is working."
   - "Use evidence-backed-agent-status to write the failing tests for our status endpoint first."
