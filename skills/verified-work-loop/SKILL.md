---
name: verified-work-loop
description: Carry multi-step build, fix or audit work to a verified stop with scoped edits, a stated safety boundary, fresh-context verification, proof tied to the final commit, and honest partial counts.
---

# Verified work loop

Turn a broad request into a bounded loop that ends in evidence, a precise blocker, or a named remaining risk. It is the cadence around the work; it does not replace deeper methods for specific claims.

## Operating contract

State four things before starting, in a few lines:

1. the observable outcome (a command exits 0, a file has this content, an endpoint returns this version)
2. the scope (what may change, what must not)
3. the safety boundary
4. the proof that will be required

Then proceed without asking. Ask only when the next step is destructive, changes credentials or billing, mutates production, needs private input from the user, or materially expands scope. Prefer the smallest coherent edits and preserve unrelated work.

## The loop

1. **Inspect first.** Configuration, ownership, running processes, existing changes, current tests. Do not edit what you have not read.
2. **Plan briefly** with explicit stop conditions.
3. **Implement in small batches**, verifying each risky batch with the narrowest meaningful probe.
4. **Broaden verification** for shared behavior, authentication, security, payments, launch state or public pages.
5. **Review the final diff or artifact** and reproduce any side-agent finding yourself before acting on it.
6. **Stop** only with verified evidence, a precise blocker, or a clearly named remaining risk.

## Side agents and fan-out

- Treat side agents as scouts whose default stance is "refuted until reproduced". Their confidence is not proof.
- A verifier gets a **fresh context**, a refute-by-default brief, and sees the artifact and its evidence, never the worker's reasoning.
- When fanning out, the merge step compares **expected inputs to received inputs**. A missing result is a loud failure, never a quiet N-1.
- Gate concurrency on CPU, memory, swap and disk. Defer heavy runs when the host has no headroom.
- Never let one model substitute silently for another: call a cross-family verifier with fallback disabled and cite its run receipt.

## Anti-spin rules

- **A runtime counterexample beats a static pass.** If a text review says PASS but a live sandboxed reproduction shows the defect, the defect wins.
- **Proof must postdate the final commit.** Reject any test log older than the current head commit (compare its timestamp with `git log -1 --format="%H %cI"`) and re-run on the exact final id.
- **Patch a verifier's finding verbatim.** Paste the finding word for word into the fix, then have the same verifier confirm the changed lines.
- **Never round up.** Nine of ten closed is nine of ten. Quote the residual counterexample verbatim beside the closed count.
- **A conclusion goes after its evidence line,** never before it. If the command and the claim disagree, you asserted the result rather than found it.

## Probe hygiene

- A fixture that omits the field a branch reads exercises the wrong code. If most checks in a new self-test answer the same "not found" before reaching the branch you care about, the suite is empty, not the tool broken.
- A probe that fails for an environmental reason manufactures a class of findings (a hard-coded user id, a missing path). One uniform answer across dozens of items is a broken probe, not a finding. Assert that the probe itself succeeded before aggregating.
- Generate timestamps from the system clock and state the zone; never type one.
- An empty result must say why: no data, unreadable, filtered and unreachable are different states.

## Final labels

End with the one label the evidence supports and the command behind it:

- `VERIFIED`: name the exact passing command, probe or artifact.
- `CODE-SHIPPED-NOT-VERIFIED`: name the change and why the runtime check did not run.
- `BLOCKED`: name the blocker and the next action.
- `INCONCLUSIVE`: name what was checked and why it was not decisive.

Do not flatten mixed results into one green status.

## When to use

- A task spans several steps, files or agents and a status claim needs live proof.
- You are asked to verify, harden, stress test or "keep going until it works".
- A previous run ended with confident claims nobody could reproduce.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `verified-work-loop` skill by name.

Example prompts:

- "Use verified-work-loop to fix the failing export job: state the outcome and proof first, then iterate and finish with a labelled result."
- "Use verified-work-loop to review this completion report and tell me which claims lack proof tied to the final commit."
