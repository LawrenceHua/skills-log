---
name: agent-minting-gate
description: Decide whether a task needs a new agent at all, then write a bounded spec with exact write scope, an independent verifier, a negative control, a lifetime and an earned path to permanence.
---

# Agent minting gate

Copying a generic "helper agent" template creates duplicates of agents you already have, with wide write access, no stop condition and nobody checking the result. Build an agent from the task and from how its work will be proven, and only after showing you need one.

## 1. Climb the ladder, stop at the first rung that works

| Rung | Use when | Result |
|---|---|---|
| Reuse | An existing agent or script already owns this domain | Ask it. No new agent |
| Specialize | It owns the domain but needs a narrower brief | One read-only run with that brief |
| Mint ephemeral | The task needs its own write scope or workflow | New agent with a lifetime limit |
| Propose permanent | An ephemeral agent has repeatedly proven useful | A person approves it |

Recurring monitoring is usually a scheduled check plus a wake-up of an existing agent, not a new always-running agent.

## 2. Write the spec before spawning

1. **Task anatomy.** A concrete objective with no placeholders, the rawest inputs, the irreversible boundaries and the evidence that will show success.
2. **Scope.** List exact files for reading and a separate list of exact files for writing. No directories, wildcards or hidden tool and hook folders. No credentials, build hooks or the agent's own verification records. Read-only agents get an empty write list. Mutating agents name their rollback (backup or restore command).
3. **Models.** Pick the builder and the verifier from evidence that each works right now, such as a recent successful call, not from a name in an old config. Use a different model family for the verifier where you can.
4. **Verifier.** The default verdict is "refuted". The check is a command or reviewer the builder did not write and cannot edit. Add at least one negative control: an input that must be rejected with a non-zero result.
5. **Messaging limits.** If agents can wake each other, cap hop depth and set a cooldown floor.
6. **Bounds and retirement.** Maximum wall time, maximum lifetime, a free-disk or resource floor and an explicit condition that retires the agent.

Lint the spec with code before spawning. Refuse placeholder text, directory scopes, a self-grading verifier, missing rollback or unbounded lifetime.

## 3. Earn permanence

Every new agent starts temporary. Consider keeping it only after:

- at least three separate verified runs, not one run counted three times;
- no safety-rule violations in any recorded run;
- a measured improvement over doing the task without it;
- run records tied to a hash of the objective, scope and verifier, so widening any of them resets the count;
- a person's approval.

A hash in a file you can write is a guard against stale or accidental reuse, not proof against a hostile process running as the same user. Do not claim more.

## Never

- Mint before showing that reuse and specialize are not enough.
- Let an agent grade its own output.
- Invent a fallback "it worked" record when a model or check is unavailable. Stop instead.
- Grant a write root such as the home directory or a repository top level.

## When to use

- You are about to create a subagent, specialist or persona.
- Your agent roster is growing with overlapping members.
- An agent asks to become permanent or to get wider access.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `agent-minting-gate` skill by name.

Example prompts:
- "Use agent-minting-gate: do I need a new agent for weekly dependency triage, or does one of my existing ones cover it?"
- "Use agent-minting-gate to write and lint a spec for a temporary agent that may only edit `docs/changelog.md`."
