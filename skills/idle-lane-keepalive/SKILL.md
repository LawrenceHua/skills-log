---
name: idle-lane-keepalive
description: Check a long-running agent lane on a schedule, tell a real stall apart from done, out-of-budget or waiting-on-owner, and restart progress only through the lane's sanctioned takeover path.
---

# Idle lane keep-alive

A lane is a machine, a long-running agent session or a queue channel that should keep moving while its owner is away. Most "idle" lanes are not stuck: they are finished, rate limited or waiting on a person. Pushing those wastes effort or causes harm. This skill separates them and acts only on the true stall.

## Inputs
- The lane's activity signal (last post in its channel, session log modification time, queue claims).
- Its queue: is work waiting?
- The sanctioned takeover or continue mechanism for that lane, and who owns it.
- An idle threshold (for example 60 minutes).

## Steps
1. **Read activity.** Note the last activity time in the owner's time zone and what it was.
2. **Classify:**
   - **Active:** activity inside the threshold → do nothing.
   - **Done:** queue empty → do nothing.
   - **Out of budget or rate limited:** the lane says so → not a stall. Note when the budget resets and wait.
   - **Waiting on the owner:** the last item is a question → make sure it is in the owner's next batch; do not push.
   - **Stalled:** work queued, idle past the threshold, none of the above.
3. **For a stall:** trigger the lane's own takeover or continue path (for example ask its supervisor lane to resume) and leave a progress note where that lane reports.
4. **Check once more after one interval** that activity resumed. If it is still stalled after two tries, escalate to the lane's owner with the timeline.
5. **Keep lanes apart.** Lanes belonging to different organizations or accounts keep their data in their own workspaces and channels.

## Outputs
- A quiet audit line for active and done runs.
- A resume action plus a progress note for stalls.
- One escalation after repeated stalls, with a timeline.

## Verification
New activity appears in the lane within one interval after a resume.

## Stop rules
- Never type into another agent's interactive session, kill or restart sessions, or restart supervisor services. Use only the documented takeover path.
- If the lane's channel would need a post under the owner's name and no standing rule covers it, draft it for the owner instead.
- No sends outside the lane's own channel, no data crossing between workspaces, no secrets in notes.

## When to use
- An overnight or away-from-keyboard run should continue without babysitting.
- Several lanes share a queue and some go quiet.
- You are writing the schedule and rules for a watcher that nudges lanes.

## How to use
1. Copy the `idle-lane-keepalive` folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name and tell it each lane's activity signal and takeover path.

Example prompts:
- "Use idle-lane-keepalive to check these three lanes and tell me which are stalled versus done or rate limited."
- "Use idle-lane-keepalive to draft a half-hourly watcher routine for the build lane with a 60-minute threshold."
