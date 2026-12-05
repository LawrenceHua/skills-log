---
name: cheapest-first-leak-sweep
description: Run a read-only resource and process leak sweep in cost order, with a defined finding threshold and a named fix owner per row, and spot-check that recent completion claims still hold.
---

# Cheapest-first leak sweep

Unattended setups leak slowly: disk fills, orphan workspaces and virtual environments pile up, processes outlive their owners, memory creeps, secrets land in logs, scheduled jobs fail quietly, and "done" claims go stale. A sweep catches these in order of cost, never fixes anything itself, and hands each finding to the party who owns the fix.

## Rules
- Detection is read-only. Deletion, configuration changes, credentials and spending go to a human owner with evidence.
- Never print a secret. Report file and line, at most the first four characters of the key, and its length.
- For customer-data exposure, review code and configuration only; never fetch the data to check.

## Sweep order (cheapest first)

| # | Leak | Read-only check | Finding when | Fix owner |
|---|---|---|---|---|
| 1 | Disk fill | Free space now, rate of change per hour, top writers by delta | A configured band is crossed or free space falls by more than ~5 GiB/hour | The writer's owner; a person approves any cleanup |
| 2 | Orphan workspaces and virtual environments | List build, scratch and agent work folders to a shallow depth with size and last-modified time | No task record names it in 24 hours and no live session owns it | Coordinator opens an incident; deletion is a human decision |
| 3 | Orphan processes and sessions | Compare running sessions with leases or claims | A process with no lease, or a session older than ~6 hours with no activity line | The owner named in the activity log, else the coordinator |
| 4 | Memory and swap | Swap use, memory pressure, idle model servers, largest resident processes | Swap high for 30 minutes, a model idle over 30 minutes, one process far above its normal size | The owning job; pausing (never killing) is the most a sweeper does |
| 5 | Secrets in logs and files | Run the repo's secret scanner and a pattern lint over logs | Any secret-shaped hit | Security; the hit's owner rotates, not the sweeper |
| 6 | Customer-data exposure (prevention only) | Code review of signed-link lifetimes, logged URLs, bucket policy source | A public URL pattern in code or logs | Security review, then the product owner |
| 7 | Silently failing scheduled jobs | A routine has no audit line within twice its period; scheduler shows a non-zero exit against its baseline | A new failure, or the same one for more than 3 days | The job's owner; missing credentials are a human item |
| 8 | Process breach | Compare deploy, send, delete and publish log lines with the written authority and approval times | An action outside its grant or before its approval | Incident to the coordinator plus the human owner |
| 9 | False completion | Re-run the evidence command of three randomly chosen finish lines from the last day | The re-check disagrees with the claim | The claimer's lead |
| 10 | Spend drift | Compare billing readings with logged start lines | Spend with no matching start record | Human owner only |

## Fix flow
1. Detect and open an incident with priority and evidence.
2. The owner acknowledges.
3. The fix runs in a normal working lane, never inside the sweep.
4. A **different** agent re-runs the original check and records a verifier-labelled finish.
5. If the same bug returns twice, add a one-line regression check to the table.

## When to use
- Disk, memory or swap moves fast and nobody owns the cause.
- A process, environment, session or folder has no clear owner.
- A scheduled routine may be failing silently, or a log might contain a secret.
- You want a repeatable weekly hygiene pass for an agent-heavy machine.

## How to use
1. Copy the `cheapest-first-leak-sweep` folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name, and give it the bands, folders and logs that apply to your machine.

Example prompts:
- "Use cheapest-first-leak-sweep on this workstation, read-only, and give me findings with owner and evidence."
- "Use cheapest-first-leak-sweep to add the false-completion spot check to our weekly hygiene routine."
