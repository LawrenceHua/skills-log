---
name: agent-concurrency-ramp
description: Measure how many agent CLI processes a machine can really run at once, using a guarded ramp that reports unmeasured when the evidence is not there.
---

# Agent concurrency ramp

A concurrency cap in a config file is a policy, not a measurement. Idle processes and interrupted batches say nothing about capacity either. This protocol ramps real work under resource guards and records what completed.

A ramp makes model calls, so it spends quota or money. Get the owner's agreement, and state the ramp's ceiling before starting. That ceiling does not authorise the same fan-out in normal work.

## Protocol

### 1. Fix the rules before the first run

- One machine, one CLI, one model, one batch at a time, with no fallback to another model or account.
- A trivial no-tool prompt that asks for a unique token per worker.
- Levels that start at one worker and roughly double, with a hard ceiling.
- A maximum for load and floors for free memory and free disk. Write down exactly which counter each one reads. Below, "crossing a floor" includes going over the load maximum.
- A time limit for each worker and for the whole ramp.
- A new output directory per run.

The result describes this workload only. Workers that build, test or index need their own ramp.

### 2. Take a baseline

Pause what you are entitled to pause and do not kill unrelated work. Sample more than once to see whether the machine is steady.

- macOS: `uptime`, `vm_stat`, `sysctl vm.swapusage`, `df -g <output-directory>`
- Linux: `uptime`, `/proc/meminfo` (`MemAvailable`, `SwapFree`), `df -BG <output-directory>`

Keep memory measures distinct. On macOS, free pages times the page size (printed by `vm_stat`) differs from the free percentage printed by `memory_pressure`, which counts reclaimable memory. Free pages can be low on a healthy Mac because spare memory holds caches, so a floor on them alone may block every run. Choose the counter before the first run and do not swap it after a run fails. Run `memory_pressure` with no options: its options create or simulate pressure.

If the baseline is already below a floor, do not start. Record `BLOCKED`. That is not a capacity of zero.

### 3. Run each level

- Check the floors before **each** worker starts, and keep sampling while workers run. Load average lags, so do not rely on it alone.
- Start each worker in its own process group (in Python, `start_new_session=True`) and record the process and group ids. Confirm the group id equals the worker's process id.
- Record start and end times and confirm the workers overlapped. If they ran one after another, the level was not tested.
- On a floor crossing or a timeout, end the ramp. Signal only the groups you started: terminate, wait a short grace period, then kill what is left. Refuse to signal group 0, group 1 or the harness's own group, because a wrong id can stop the harness or everything you own.
- After every level, collect each worker's exit status, then confirm its group is empty: `pgrep -g <pgid>` exits 1 when nothing matches. Exit 2 or 3 is an error, not proof.

### 4. Accept a worker only on full evidence

- Exit status zero.
- The CLI's own completion event, if it emits one.
- The exact expected token.
- No unexplained errors on standard error.
- Its process group empty.
- No resource stop.

A correct answer followed by a kill is not a completion. A parent that exits zero while its background tasks were stopped is not complete either: require a result from every child.

### 5. Classify failures

Keep these apart, because only the first is about the machine:

| What happened | What it shows |
|---|---|
| A floor was crossed | Resource stop at this level, under this baseline |
| Usage limit or rate limit | Account quota, not hardware |
| Sign-in or model-route error | Setup fault |
| The CLI stopped background work at its own wait limit | Lifecycle setting |
| A worker hit your time limit | Nothing by itself; the service may have been slow |

One sample cannot attribute a memory drop to one worker when other software is running.

### 6. Report

State the highest level at which a whole batch was accepted, the number of repeats, the baseline, the floors, the CLI version, the model and the raw sample files. Word it as "at least N for this workload". If the ramp ended at its ceiling, or on a quota or setup fault, say that no hardware limit was found. If no whole batch passed, write `UNMEASURED`. Keep the normal cap unchanged until the owner decides otherwise.

## Check the harness first

Before a real ramp, use a stub command in place of the agent and confirm that:

- A floor set above current free memory blocks admission.
- A floor crossed mid-run stops the workers and leaves their groups empty.
- A wrong token, a non-zero exit, a lingering child and a worker that ignores the terminate signal are each rejected, and the last two are cleaned up.
- A correct stub is accepted.

A harness that has never failed has not been tested. It also cannot clean up after being force-killed or after power loss, or catch children that leave their process group.

## When to use

- Someone asks how many agents this machine can run.
- You want to raise a fan-out cap.
- A cap is being quoted as if it had been measured.

## How to use

1. Copy the `agent-concurrency-ramp` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the agent-concurrency-ramp skill to plan a ramp on this laptop. Ask me for the floors and the ceiling before running anything."
   - "Use agent-concurrency-ramp to check whether our stated limit of parallel agents is backed by these logs."
