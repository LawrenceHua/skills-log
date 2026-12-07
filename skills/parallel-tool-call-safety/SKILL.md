---
name: parallel-tool-call-safety
description: Run an agent loop's read-only tool calls concurrently while keeping mutations sequential, results ordered and timeouts from cascading into weaker fallbacks.
---

# Parallel tool-call safety

Running tool calls concurrently makes agent turns much faster, and a careless version corrupts files, scrambles output streams or hides failures. Separately, a turn timeout that is too short for several helper calls can push the system onto a weaker fallback that cannot use tools at all.

## 1. Admit a batch only if every call is safe

Run a batch in parallel only when all of these hold:

- it has two or more calls;
- **every** call is on an explicit allowlist of read-only or isolated tools (read, search, list, lookup, consulting an independent helper);
- this is not a turn that performs a real-world action.

Writes, edits, shell commands, UI control and any mixed batch run one at a time. A single mutating call makes the whole batch sequential. An action turn is sequential and runs its action once; reject a duplicate.

## 2. Keep it deterministic

- Bound the worker pool (four is a sensible start).
- Serialize writes to any shared output stream with a lock, so event frames never interleave.
- Return results in the original call order and with the original call IDs, not in completion order.
- Apply repeated-failure breakers (for example, stop after four identical consecutive failures) in original call order, after results are collected.
- When the round limit is reached, run one final tool-free turn that summarizes what was gathered, so verified work is not thrown away.

## 3. Stop timeout cascades

1. Add up the realistic worst case: rounds times slowest tool calls, plus any pre-processing. Set the turn deadline above it. Keep it finite and reject zero, negative, infinite or not-a-number values.
2. Check what a timeout does next. If it puts the main model into backoff and routes the next request to a path without tools, one slow turn becomes several failed ones.
3. Give optional pre-processing (such as a local model that enriches the prompt) its own cooldown: after a **timeout**, skip it for a few minutes. Do not trip the cooldown on other errors.
4. Input validation and safety screening must still run while a stage is being skipped.

## 4. Nested agents

Cap delegation depth, pass the list of visited agents to reject cycles and self-calls, give each child its own timeout and kill its whole process group when it expires. Children get no more permission than the parent.

## 5. Tests to require

- Three staggered calls finish in about the time of the slowest one.
- A larger batch never exceeds the worker limit.
- A read, write, read batch never has two calls active at once.
- Hundreds of concurrent stream writes all parse.
- A duplicate action is refused.
- After a simulated timeout the optional stage is skipped immediately; after a different error it is retried.

## When to use

- Adding concurrency to a tool-using agent loop.
- Debugging turns that die partway, followed by a string of weaker answers.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `parallel-tool-call-safety` skill by name.

Example prompts:
- "Use parallel-tool-call-safety to review our tool dispatcher and add the missing tests."
- "Use parallel-tool-call-safety: long multi-agent turns die at two minutes and the next replies cannot use tools. Trace why."
