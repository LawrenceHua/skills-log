---
name: sandbox-aware-verification-split
description: Split verification between an OS-sandboxed reviewer and an unsandboxed fresh verifier so permission errors never become false refutations, and lint an evidence receipt bundle before handing it to an approval gate.
---

# Sandbox-aware verification split

Two loops waste hours in agent verification. First, socket, loopback and network tests get sent into a sandboxed reviewer, fail with a permission error, and come back as a confident but false "REFUTED". Second, an evidence bundle is handed to an approval gate in the wrong shape, so the gate refuses, the agent retries, and nobody learns why. This skill removes both.

## 1. Classify tests before choosing a verifier

Scan each target test file for what it needs from the host:

| Needs | Examples |
|---|---|
| Nothing outside memory and the working tree | pure unit tests, syntax and type checks, diff and hash checks, regex or privacy screens |
| Listening or connecting sockets | a local HTTP server on loopback, a Unix-domain socket, an IPC test |
| The outside network or live services | HTTPS probes, a deploy readback, a store or API check |
| The real scheduler or other daemons | reading a live job's state |

Route by that table:

- **Sandboxed reviewer** (read-only or workspace-write): only the first row. It is deterministic and isolated, so a failure there is a real logic defect.
- **Fresh unsandboxed verifier** (new context, default stance "refuted until I reproduce it"): the other rows. A sandbox commonly blocks `bind`, Unix sockets and outbound connections with an "operation not permitted" error, which looks like a failed test but is a blocked environment.

A cheap static classifier is enough: grep each test file for socket, server, `127.0.0.1`, `unix://`, `http`, and subprocess calls to scheduler tools, and print a label per file. Treat an unreadable or unknown file as "needs unsandboxed" rather than guessing.

## 2. Read a refutation before believing it

When a sandboxed reviewer refutes something, check the error text first. A permission error, an "address not available", or a blocked connection means **inconclusive for this surface**, not "the code is wrong". Re-run only that check on the unsandboxed surface and quote both results.

Also give a sandboxed reviewer a private temp directory with owner-only permissions; a world-writable temp directory both weakens the isolation and produces noisy failures.

## 3. Lint the evidence bundle before the gate

If a gate (a merge gate, a release rule, a policy engine) accepts evidence receipts, validate the bundle yourself first. Typical rules, to be confirmed against your gate:

1. **Scope parity.** The action, resource, destination and environment you pass must match a live rule exactly. A swapped resource and destination, or a filesystem path where an id is expected, falls through every rule and creates a new "novel action" request nobody needed.
2. **Shape.** Evidence is an object with a small fixed set of keys (receipt path, digest, subject). A bare `true` is a self-attested claim and is rejected.
3. **Location.** The receipt must be a regular file under an allowed evidence root, not a temp folder or a repository checkout, and not a symlink escaping the root.
4. **Freshness and size.** Within the allowed age and size bounds, and not dated in the future.
5. **Digest.** The file's SHA-256 equals the digest you supply.
6. **No negative lines.** The receipt contains zero lines such as `RESULT: FAILED`, `VERDICT: REFUTED` or `BLOCKED`, even inside quoted history. A passing receipt must not quote earlier failures verbatim.
7. **Verdict line per predicate.** Each predicate wants a specific verdict pattern (for example "RESULT: VERIFIED", "SELFTEST PASS"). For a commit-bound check, the subject must be a full 40-character commit id that appears in the receipt text.
8. **Stale predicates.** If a rule references a check that no longer exists, say so loudly instead of retrying.

Print `GO` only when all rules hold, otherwise `REFUSE` with the failing rule. Only after `GO`, call the real gate.

## 4. Workflow

1. Classify the tests (section 1) and send each group to the right surface.
2. Write each passing receipt into the allowed evidence root with no negative lines, and record its SHA-256.
3. Lint the bundle (section 3) until it prints `GO`.
4. Call the gate once. If it still refuses, the refusal reason is new information; do not loop.

## Never

- Never send a socket, loopback or live-network test to a sandboxed reviewer and treat its permission error as a verdict.
- Never pass a bare boolean as evidence.
- Never quote a failing verdict line inside a receipt that is supposed to pass.
- Never place a receipt outside the allowed roots and hope the gate is lenient.
- Never guess which argument is the resource and which is the destination; lint scope first.

## When to use

- A verification round returned "refuted" with a permission or socket error.
- You are about to split checks between a sandboxed agent and a normal one.
- A policy or merge gate keeps refusing an evidence bundle, or keeps creating approval requests you did not expect.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `sandbox-aware-verification-split` skill by name.

Example prompts:

- "Use sandbox-aware-verification-split to sort these test files into sandbox-safe and needs-unsandboxed, then plan the two verification runs."
- "Use sandbox-aware-verification-split to lint this evidence bundle against our gate's rules before I call it."
