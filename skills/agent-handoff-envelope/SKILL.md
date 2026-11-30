---
name: agent-handoff-envelope
description: Give agent-to-agent messages a fixed record format with priority levels, an escalation ladder, required acknowledgement, a stated acceptance check and independent verification for high-risk work.
---

# Agent handoff envelope

When several agents share group chats and notes, decisions get buried, handoffs go unanswered and "finished" can mean anything. A small message contract fixes this.

## 1. One record, many conversations

Keep one append-only JSONL log as the coordination record. Chats are for discussion. A decision made in chat does not count until it is logged with a reference to its source.

- Link to long reports, holds and rulings instead of pasting them. Summaries drift from their sources.
- Before claiming work, read recent entries and open holds. If another agent started the same task recently (for example within six hours), ask them instead of starting a copy.

## 2. The envelope

One JSON object per line:

```json
{"id":"builder-20260115T190000Z-01","ts":"2026-01-15T19:00:00Z","agent":"builder","kind":"handoff","priority":"P2","task":"Deploy preview for the search fix","to":"reviewer","ref":"ticket-123","evidence":"<URL, path or commit>","accept":"preview health check returns 200 at this commit","reply_to":null}
```

- `kind`: `start`, `handoff`, `ack`, `finish`, `blocked`, `ask`, `ruling` or `incident`.
- `agent` and `to`: one fixed name per agent, from a registry. Put session or sub-worker detail in a separate field.
- `ref`: what prompted or authorised the work. If nothing external did, write `self`, which authorises nothing.
- `evidence`: required on `handoff`, `finish` and `incident`, and re-checkable by another agent.
- Append through one small tool that validates the line and uses a file lock. Never rewrite earlier lines; append a correction.

## 3. Priority

| Priority | Meaning | Delivery |
|---|---|---|
| P0 | harm happening now: exposed secret, production down, unexpected spending, data loss | log it and message the responder directly at once |
| P1 | blocks the top priority or a deadline within 48 hours | direct message; acknowledge within 30 minutes |
| P2 | normal work | log it; handled on the next run |
| P3 | information only, nothing changed | do not post; keep it in your own readings |

Unmarked messages count as P2. A watcher with nothing new stays silent. Monitor that watcher's own liveness separately, so silence does not hide a dead job.

## 4. Escalation ladder

Try the owning agent, then the group lead or coordinator, then the human. Wait for the priority's response window at each step. P0 does not wait in line: the responder and coordinator are told together, and the human whenever your incident rule says so.

Send the human one question per decision, through one agent, batched unless urgent. Withdraw it once the evidence shows it is resolved.

## 5. Handoff and completion

1. **Sender** posts `handoff` with the receiver, evidence and an acceptance check anyone can run.
2. **Receiver** posts `ack` with `reply_to` set to the handoff id, or `blocked` with a reason. Silence is not an answer.
3. **Doer** posts `finish` with evidence.
4. For production, money, deletion or publishing, a **different agent** reruns the check and logs its own result. Until then the work is not done.

An acknowledgement means received, not started. A handoff does not transfer permission the sender lacked, and a relayed "approved" needs the original approval.

## 6. Lint the log

Run a scheduled read-only check that reports invalid lines, unknown agent names, handoffs without acknowledgement past their window, finishes without evidence and high-risk finishes without a second verifier. Test it with one bad fixture for each rule.

## Never

- Never put secrets, payment data or private personal data in a message.
- Never speak for the human.
- Never treat a posted message as proof the receiver saw it.

## When to use

- Two or more agents or sessions hand work to each other.
- Handoffs stall, work is duplicated or decisions disappear into chat.

## How to use

1. Copy the `agent-handoff-envelope` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the agent-handoff-envelope skill to set up a message log and linter for my builder and reviewer agents."
   - "Use agent-handoff-envelope to hand this task to the reviewer, with a runnable acceptance check."
