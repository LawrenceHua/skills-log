---
name: parallel-agent-runtime-traps
description: Preflight and diagnose operating-system and CLI traps in parallel coding-agent runs, including git worktree write access, shared process groups, expired sign-ins, hidden prompts, buffered output and mismatched timeouts.
---

# Parallel agent runtime traps

When several command-line agents run at once, a run that produces nothing may have failed because of its environment, not its model. Check the runtime before changing the prompt or the model. CLI behaviour differs between tools and versions, so confirm each point against the tool you use.

## 1. Linked git worktrees and sandboxes

In a linked worktree, `.git` is a file that points elsewhere. The index sits under the main repository's git directory, and new objects and shared refs go to the common git directory. A sandbox that allows writes only inside the worktree can let an agent edit files and then fail at `git add` or `git commit`.

```bash
git rev-parse --path-format=absolute --git-common-dir
```

(`--path-format` needs git 2.31 or later.)

Grant write access to that directory, and to any lock or state directory your coordination tool uses, with your CLI's option for extra writable paths. This widens what the agent can change, including shared history and hooks. If that is too much, use a separate clone, or let the controller do the commit.

## 2. Shared process groups

In a non-interactive shell, background jobs usually stay in the shell's process group. If a timeout or cleanup step signals the whole group, sibling agents die with the target.

- Start each long run in its own session. In Python use `subprocess.Popen(..., start_new_session=True)`. On Linux you can also use `setsid`, which macOS does not ship by default.
- Record each run's process id, group id and start time.
- A detached run no longer dies with its parent, so you now own its timeout and cleanup. Signal only a group you recorded and have just confirmed is still yours.

## 3. Expired sign-in

An expired login can stop several headless runs with little visible output. After a long idle period, or when many runs come back empty together, search their error logs for expired-login messages and 401 or 403 responses before retrying. Run one small authenticated probe before launching a batch. Re-authentication belongs to the account owner.

## 4. Prompts nobody will see

An unattended agent can wait indefinitely on an approval prompt, or on a background task it started. Put this in every brief:

> Do not start background tasks. Do not delete files. If you hit an approval prompt or a restriction, use a permitted read-only path or stop and report BLOCKED with the reason.

Then set the tool's non-interactive options so a refused action fails instead of waiting. Do not switch off approvals just to avoid the wait.

## 5. The agent delegates its own job

A worker can read a global "delegate implementation to other agents" rule and apply it to itself, then exit 0 after writing a brief instead of a change. Say in the brief: "You are the assigned implementer. Make the changes yourself and do not delegate them." Check the diff, not only the exit code.

## 6. Empty output while still running

Some tools buffer output when it is redirected. A zero-byte file from a live process proves nothing. Check the process and the error stream, and wait for exit or the agreed timeout before calling it empty.

## 7. Nested timeouts

A wrapper often has its own default timeout inside yours. Find both. Set the outer limit longer than the inner one plus cleanup time, so the inner tool can report why it stopped.

## 8. Flags that differ by mode

Flags accepted interactively may be rejected in prompt or headless mode. Check the installed version's help, then run a trivial prompt with the exact flags you will launch with.

## 9. Pinned executables

If other scripts verify a tool by hash, replacing the file breaks them. Search for the recorded hash and the pin variable before updating, and update or notify each consumer.

## 10. Truncated instruction files

Some agents load only part of a large auto-loaded instruction file. Check the documented limit, keep hard restrictions near the top and verify that the agent can quote a rule placed near the end.

## Diagnosis record

For each failed run, note: process still alive, exit code, elapsed time, last error lines, sign-in state, files changed and which trap above matched. If none matched, say so instead of guessing.

## When to use

- Before launching detached, parallel or worktree-based agent runs.
- Runs stall, return nothing or die when another run is stopped.

For launching and verifying a single headless run (input redirection, output capture, mutation checks), pair this with a headless launch checklist.

## How to use

1. Copy the `parallel-agent-runtime-traps` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the parallel-agent-runtime-traps skill to preflight three agents, each in its own git worktree."
   - "Two of my background agent runs died when a third timed out. Use parallel-agent-runtime-traps to diagnose it."
