---
name: event-driven-agent-wakeups
description: Replace timer-driven model polling with cheap deterministic sensors that wake an agent only on a real state change, with loop, depth, budget, cooldown and storm limits on agents waking each other.
---

# Event-driven agent wakeups

An agent started on a fixed timer pays to look at state that has not changed. Agents that can wake each other add a second risk: two of them can bounce work back and forth until a quota is gone. This method separates sensing, which is ordinary code, from thinking, which costs money.

## 1. Sense without a model

For each thing you watch, write a deterministic check that returns a small discrete state, such as `healthy`, `degraded` or `down`.

- Convert noisy numbers into bands. Use different thresholds to enter and leave a band, so a value near the line does not flap.
- Leave timestamps, counters and request ids out of the compared state.
- A sensor that fails to run returns `unknown`, never `healthy`.
- Store the last handled state and compare. Unchanged means no event and no wake. Count suppressed polls so you can see the sensor is alive.

## 2. Wake on transitions only

Each event records the source, old state, new state, time and a chain id. A chain is the series of wakes that follow from one original event.

Save a state as handled only when its wake was accepted. If a wake is postponed because the machine is busy, or suppressed by a cooldown, leave the transition pending. Otherwise de-duplication swallows it and nobody ever hears. When a postponed item comes up again, re-read the current state first.

## 3. Limit agent-to-agent wakes

Enforce these in one dispatcher that all wakes go through. A rule written only in prompts is not a limit.

| Limit | Refuse when | Starting value |
|---|---|---|
| Self-wake | an agent wakes itself | never allowed |
| Cycle | the target is already in the chain | never allowed |
| Depth | the chain would exceed its hop limit | 2 hops |
| Turn budget | the chain would exceed its allowance for its risk level | routine 2, standard 5, high stakes 8 |
| Cooldown | the same pair or topic fires again too soon, or a caller asks for a cooldown below the floor | set a floor |
| Storm breaker | too many wakes in a time window | 6 in 10 minutes |

The values are starting points; tune them from your own logs.

- A missing chain id must not reset the budget. The dispatcher assigns and tracks it.
- When the storm breaker opens, wakes are refused. After a wait, allow exactly one trial, claimed atomically. Success closes the breaker; failure reopens it with a longer wait.
- A failed dispatch is recorded as failed, with its own exit status. Do not silently count it as a used turn or as a delivery.
- Give each refusal a distinct reason code.

## 4. Scale review with risk

When a wake starts non-trivial work, attach reviewers by risk level: deterministic checks only for routine work, one independent reviewer for standard work, two for high-stakes work. Where you have several model families, give reviewers a different family from the builder, and refuse a same-family reviewer openly instead of substituting one silently.

## 5. Keep forbidden actions off the bus

Define request classes that can never be dispatched, such as destructive actions, secrets in a message body, crossing a data boundary or overriding a stop switch. Check at the dispatcher and refuse with a reason. Never echo a detected secret.

## 6. Delivery is not progress

An emitted event proves only that something was sent. Check for a receipt that the target started, and later for a result. Provide a status view with suppressed polls, active chains, failed dispatches, refusals and breaker state.

## 7. Test with controls

Use a temporary store and a fake dispatcher. Show that an unchanged state causes no wake, a transition causes one, each limit refuses its case, a postponed transition still fires later and only one trial passes a half-open breaker.

## Never

- Never start a model on a timer when plain code can tell that nothing changed.
- Never let agents wake each other by a side path around the dispatcher.
- Never report a handoff as running without a start receipt.

## When to use

- Scheduled agent jobs mostly report "no change".
- Agents trigger each other and you need to rule out loops.
- You are adding a monitor that should call a model only when something happens.

## How to use

1. Copy the `event-driven-agent-wakeups` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the event-driven-agent-wakeups skill to turn my 15-minute agent cron into a state-change sensor."
   - "Use event-driven-agent-wakeups to review our agent dispatcher and show which loop or storm cases it would let through."
