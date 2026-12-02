---
name: producer-consumer-contract-check
description: Before shipping a new payload, card, scheduled guard or release summary, mechanically prove the real consumer reads what the producer emits, every alias key is screened, no schedule gap exists and a "nothing protected changed" claim matches the diff.
---

# Producer-consumer contract check

Many defects in multi-part systems share one root cause: a producer, a guard or a summary drifted away from what its real consumer reads. Typical shapes:

- A notification promises "one tap does X", but the job that does X reads a different folder or channel, so the request is never picked up.
- A service renames fields (`title`, `thread_messages`, `from_agent_id`) while the app still decodes the old names (`goal`, `messages`, `sender`).
- A redaction check inspects only the alias key that "won" a fallback chain, so a clean key shadows a sensitive one.
- A guard job stops running before the producer and consumer ticks it is meant to cover, leaving a blind window.
- A report says "no tests, workflow or policy files changed" and was typed by hand, not computed from the diff.
- A dashboard counts static text instead of the live directory the consumer actually reads.

Do the four checks below, mechanically, before declaring a handoff done. Write each as a small script or command so it can be re-run by someone else.

## Check 1: the real reader exists and agrees

1. Capture a **real sample** of what the producer emits (a saved JSON payload, not the schema document).
2. Find the **consumer's source** and quote the exact `file:line` that reads the channel, folder, queue or endpoint the producer writes to. If you cannot quote a line, the channel is unread.
3. List every key in the sample and confirm the consumer source references each one it needs. Report keys the producer emits that nobody reads, and keys the consumer expects that the producer never emits.
4. For fallback groups (`sender|from_agent_id`, `goal|title`, `messages|thread_messages`), confirm the consumer handles **every** alias, not just the first.
5. Never promise "one action triggers X" in user-facing text until step 2 has produced a quoted line.

A minimal checker can be a short script that takes `--producer-json`, `--consumer-file`, `--channel-token` and `--alias-groups`, and exits non-zero when the token or any key is missing from the consumer source.

## Check 2: screen all aliases, not the winner

Wherever code picks the first non-empty key from a group and then runs a secret, privacy or policy screen, the screen must run over **every** key in the group first. Test with a payload where the winning key is clean and a lower-priority key is marked sensitive; the output must be refused or redacted. Add that case as a permanent regression test.

## Check 3: no blind window in schedules

When a guard is supposed to cover the time between a producer tick (a grader, a generator) and a consumer tick (a poster, a sender):

1. Parse the **real** scheduler definitions (cron lines, systemd timers, launchd calendar and interval entries). Do not compute times in your head.
2. Expand each to concrete times for the whole target day, in one declared time zone.
3. For every producer tick, find the next consumer tick and require at least one guard tick in between. Print any pair with none.
4. Fix by adding guard ticks, not by moving the others, unless the owner agrees.

If a job uses an internal clock instead of a scheduler entry, accept explicit comma-separated `HH:MM` lists as input and say that they came from the job's configuration, not from the scheduler.

## Check 4: claim versus diff

For any sentence of the form "no X files changed":

1. Run `git diff --name-only <base>..<head>`.
2. Intersect it with protected globs: tests, contract fixtures, CI workflow files, policy and grant files, kill switches or halt flags, release configuration. Add project-specific globs.
3. Quote the exact hit list in the report. If the list is non-empty, the sentence is false and must be rewritten as "changed: ...". Treat a hand-typed "zero changed" as a defect.

## Self-test

Ship the checker with a hermetic self-test that includes a **failing arm** for each check: a consumer that lacks the key, a payload with a shadowed secret alias, a schedule with a gap, and a diff that touches a protected file. A checker that cannot fail proves nothing.

## Never

- Never claim a consumer reads a channel without quoting the line.
- Never screen only the selected alias.
- Never hand-compute schedule coverage.
- Never hand-type "nothing protected changed".
- Never trust a cached counter or static file over the live source the consumer reads.

## When to use

- Adding a new notification, card, webhook or message type that another program must act on.
- Changing field names in a service that apps or jobs depend on.
- Adding or changing a guard, watchdog or rate limiter that must cover specific schedule ticks.
- Writing a release or review summary that asserts what did not change.
- Investigating "it was sent but nothing happened".

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `producer-consumer-contract-check` skill by name.

Example prompts:

- "Use producer-consumer-contract-check on the new approval card: show me the consumer line that reads it and every field mismatch."
- "Use producer-consumer-contract-check to confirm my watchdog schedule leaves no gap between the grader and the poster, and verify my 'no test files changed' claim against the diff."
