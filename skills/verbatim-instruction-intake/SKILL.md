---
name: verbatim-instruction-intake
description: Capture a person's instructions and answers from any channel into one append-only queue with exact wording, source references, narrow scope and no duplicates.
---

# Verbatim instruction intake

Instructions given in chat, voice notes or answer cards get lost, paraphrased or widened. Send them all through one front door so every agent reads the same words.

## 1. Label the source

| Source | Treat as |
|---|---|
| The person's typed message you can open | Their instruction |
| Their answer on a card or form you can see | Their answer |
| A voice or phone transcript | Their words as transcribed. Flag unclear passages |
| Another agent saying what they said | A relay, never their decision |

Every entry needs a source reference that can be traced to the original.

## 2. Append once

Keep their wording for rules and decisions. Summarize only long status text, and say it is a summary. Write through one tool that locks the file and rejects a repeated reference:

```python
import datetime, fcntl, json, os, sys

path, source_ref, channel, text = sys.argv[1:5]
fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
with os.fdopen(fd, "r+", encoding="utf-8") as queue:
    fcntl.flock(queue, fcntl.LOCK_EX)
    for line in queue:
        if json.loads(line)["source_ref"] == source_ref:
            sys.exit("duplicate source_ref, nothing written")
    queue.seek(0, os.SEEK_END)
    row = {
        "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "source_ref": source_ref,
        "channel": channel,
        "text": text,
    }
    queue.write(json.dumps(row, ensure_ascii=False) + "\n")
```

When one message holds several items, give each its own reference, such as `message-id#2`. This script uses Unix file locking. Add fields for the responsible agent and relay status as needed.

## 3. Match batched answers

1. Pair each answer with exactly one question.
2. Mark it approved, declined, held, acknowledged or skipped.
3. Quote it, then write one scope line saying what is included and what is excluded. Example: "Renew this one certificate only. No other domain."
4. Keep skipped questions open. Silence answers nothing.
5. If an answer is ambiguous on spending, merging or another consequential act, hold it and ask once in the next batch.
6. If it conflicts with a standing rule or limit, record it, do not act, and flag the conflict.

## 4. Route and read back

Tell each responsible agent the item, quote, scope and queue reference. Send the person a short read-back of what each answer now does and which questions remain open. Schedule a check for any answer with a deadline.

Recording an instruction does not carry it out. Consequential actions still pass their own gates.

## 5. Check that intake moves

- The queue gained exactly as many rows as the items accepted.
- Each reference can be found.
- The consumer job is loaded and its last run succeeded.
- Processed output is advancing during active hours.

If the consumer stalls, report it to its owner. Do not restart or edit another agent's service without authority.

## Never

- Never rewrite queue lines. Append a correction.
- Never widen scope from one item to related ones.
- Never store passwords, one-time codes or account numbers.

## When to use

- Instructions reach several agents through different channels.
- Agents act on paraphrases or treat one "yes" as covering more.
- You need to confirm that a spoken note was captured.

## How to use

1. Copy the `verbatim-instruction-intake` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the verbatim-instruction-intake skill to record my answers to these six questions with exact scope, then read them back."
   - "Use verbatim-instruction-intake to set up one locked JSONL queue for my chat and voice instructions."
