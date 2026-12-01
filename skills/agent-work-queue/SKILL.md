---
name: agent-work-queue
description: Decide whether agent work runs now or waits, write deduplicated jobs with priorities and acceptance checks, and let one orchestrator per machine claim them within health and seat limits.
---

# Agent work queue

When every agent runs its own builds, audits and renders on the spot, model usage runs out early and machines fight over memory. Queue by default. Run inline only when the work is urgent or too small to deserve an entry.

## 1. Decide: now or queue

- **Run now** for an emergency, for a dated blocker that a queued run would miss, or for a light read of about two minutes or less.
- **Queue** builds, test suites, audits, reviews, renders, research digests, bulk edits and anything that needs a limited agent seat.

## 2. Priorities

| Priority | Meaning | When it runs |
|---|---|---|
| P0 | Money, security or production is broken now | At once, taking the next free seat |
| P1 | Blocks a deliverable due today | Next free seat |
| P2 | This week's work | Free seat and healthy machine |
| P3 | Optional, bulk or low-value work | Idle hours, on the cheapest adequate model |

Within one level, the oldest job runs first. The owner can raise any job.

## 3. Write the job

| Field | Content |
|---|---|
| `id` | One id per request, so the same ask from two places becomes one job |
| `source` | Where it came from |
| `owner` | Who verifies the result |
| `priority` | P0 to P3 |
| `target` | A named machine or `any` |
| `lane` | Model and tool |
| `brief` | Exact success criteria, commands to run and evidence to return |
| `inputs` | Input files on the target machine with their checksums |
| `gates` | The approval or standing rule the job relies on |
| `budget` | Maximum runtime and spend |
| `not_before`, `deadline` | Earliest start and due time |

Search the queue before adding. If the job exists, append your source to it. Queuing never lifts an approval gate.

## 4. Choose the machine

Give each machine a clear role and a free-disk floor. If a helper machine is offline, leave its jobs queued. Move only P0 and P1 work elsewhere, and only to a machine that can pass the same gates.

## 5. One orchestrator per machine

1. Read machine health: load, memory pressure, free disk and used seats. If any gate fails or the reading is stale, start nothing.
2. Pick the highest-priority job whose target, start time and gates allow it.
3. Claim it atomically, for example with an exclusive file lock or a compare-and-swap row.
4. Register the seat, start the worker and set a lease.
5. On finish, record the result and evidence, release the seat and clean up that job's scratch files.

Never exceed the seat cap. Run exactly one worker pool per machine. A second pool is a defect to report, not extra capacity.

## 6. Sweep the fleet

On a schedule, check for:

- Queueable P2 or P3 work that an agent ran inline.
- Expired leases and stuck jobs.
- Duplicate jobs or worker pools.
- Idle machines while eligible work waits.

Report once per sweep in a few lines. Do not kill processes or delete files without the matching approval.

## 7. Close the job

A finished worker is not a finished job. The named owner re-checks the evidence, then records which machine and model produced it, with one of `VERIFIED`, `CODE-SHIPPED-NOT-VERIFIED` or `BLOCKED`.

## When to use

- Several agents share a few machines or limited model subscriptions.
- Work piles up in parallel runs that could wait.
- You need one place to see what is waiting, running and verified.

## How to use

1. Copy the `agent-work-queue` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the agent-work-queue skill to design a JSONL job queue for my two machines, with atomic claims and a seat cap."
   - "Use agent-work-queue to sort these twelve tasks into run-now and queued, and write the job records."
