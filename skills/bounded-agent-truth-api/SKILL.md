---
name: bounded-agent-truth-api
description: Design a shared, read-only, scope-fenced status and artifact endpoint (HTTP, CLI, and MCP) so multiple AI agents orient in under 12 KB instead of dumping huge dashboard payloads or running redundant probes, with mandatory freshness timestamps, redaction counts, and honest tri-state health.
---

# Bounded agent truth API

When multiple AI agents share a workspace, dashboard, or multi-project setup, they tend to fail in two opposite ways: either every agent runs a dozen redundant shell/HTTP probes on startup, or agents fetch raw UI dashboard endpoints (`100-360 KB` of cards, logs, and CRM tables) and blow out their context windows. A bounded, read-only, scope-fenced truth layer gives every agent fast, compact, trustworthy orientation while keeping sensitive tenants isolated.

## 1. Expose one read-only truth contract across three thin interfaces

Back all interfaces by the same server-side projection (for example a cached `< 20 ms` local endpoint) so every agent reads identical facts using whichever surface its harness supports:

1. **HTTP GET endpoint:** `GET http://127.0.0.1:<port>/api/agent-truth?scope=<allowed_scope>[&project=<slug>][&section=<name>][&limit=12]`
2. **Zero-dependency CLI wrapper:** e.g. `truth-cli snapshot --json`, `truth-cli services --failing-only --json`, `truth-cli attention --needs-human --json`, `truth-cli artifacts --project <slug> --limit 10 --json`, plus `--selftest`.
3. **Read-only MCP stdio tools:** thin wrappers (`eagle_eye`, `service_health`, `attention_queue`, `work_products`, `project_status`) that call the loopback endpoint and never mutate state.

Keep the default `snapshot` payload strictly compact (target **`< 12 KB`**) with explicit `limit` caps on every list. Never return unbounded log blobs, full table dumps, or raw HTML inside the truth payload.

## 2. Enforce canonical slugs and fail-closed scope fencing

1. **Canonicalize project/domain slugs** on the server (mapping accepted aliases deterministically to canonical names) and return HTTP `400` / CLI exit `2` on unknown slugs rather than silently returning an empty list or falling back to "all projects".
2. **Fence restricted tenants fail-closed:** If your machine holds separate scopes (for example personal projects vs employer/client workspaces), enforce an explicit allowlist per scope. Any query requesting a disallowed scope (`scope=work`, `scope=all`, or a restricted project slug) must return HTTP `403` with a structured refusal reason — never silently filter and pretend the response is complete.
3. **Screen outbound fields for secrets and restricted tokens:** Run a server-side redaction pass before serializing the response and expose `redacted_count` and `secret_redactions` in the envelope so callers can verify the fence actually executed.
4. **Pin transport to loopback:** Reject non-loopback `--url` or environment overrides (`127.0.0.1` / `localhost` / `::1` only) in the CLI and MCP wrapper so an untrusted prompt cannot redirect agent truth queries to an external host (SSRF).

## 3. Require freshness metadata and honest tri-state statuses

Every JSON response from the truth layer must carry:

- `as_of`: UTC ISO-8601 timestamp when the snapshot was computed.
- `freshness_seconds`: age of the underlying data (and per-source timestamps where subsystems refresh on different schedules).
- `scope_fenced: true` plus redaction counters (`scope_redacted_count`, `secret_redactions`).
- **Honest tri-state (or five-state) statuses:** `ok`, `degraded`, `halted`, `unknown`, `unavailable`. Never coerce `unknown` or `unavailable` into `ok` or `0` failures.

Agents quoting any figure from the truth layer must carry its `as_of` timestamp alongside the number.

## 4. Map agent roles to narrow default queries

Instead of letting every specialist agent pull the entire world, assign each role the narrowest default query that answers its job:

| Agent role | Default query | What it avoids loading |
| --- | --- | --- |
| Root orchestrator | `snapshot(limit=10)` | Full per-project logs and raw dashboard tables |
| Infra / SRE agent | `services(failing_only=true)` + `attention()` | Healthy service rows and unrelated product metrics |
| Single-product agent | `project_status(project="<slug>")` + `artifacts(project="<slug>")` | Sibling projects and global history |
| Audit / QA agent | `snapshot()` + `artifacts(limit=15)` | Unbounded raw transcripts |

## 5. Separate orientation from verification

The bounded truth API is an **orientation medium**, not final proof for a ship or deploy claim:

- Use it to see what is failing, what needs human attention, and where recent artifacts live without burning context.
- Before marking any fix, build, or deployment `VERIFIED`, still run a direct external read against the live target itself (and reconcile any discrepancy with the truth dashboard).
- Include a `--selftest` with negative controls proving: unknown slugs return `400` / exit `2`, restricted scopes return `403`, non-loopback URLs are refused, secret-like strings are redacted, and `unknown` status is never coerced to `ok`.

## Never

- Never dump raw `100 KB+` UI dashboard endpoints into agent context when a bounded `< 12 KB` truth projection answers the question.
- Never allow `scope=all` or cross-tenant queries to bypass scope isolation.
- Never allow non-loopback URLs in local truth CLI or MCP wrappers.
- Never collapse `unknown` or `unavailable` probe states into `ok` or `0`.
- Never treat a cached truth snapshot as sufficient proof to mark a deploy or bugfix `VERIFIED` without a direct live read.

## When to use

- Building a shared status, health, or artifact layer for multiple AI agents working across several repos or services.
- Fixing agents that burn tens of thousands of tokens reading raw dashboard JSON or repeating identical health checks.
- Adding strict tenant isolation, secret redaction, and freshness metadata to an internal agent MCP server.

## How to use

1. Copy the `bounded-agent-truth-api` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `bounded-agent-truth-api` skill by name.
3. Example prompts:
   - "Use the bounded-agent-truth-api skill to design a `< 12 KB` `/api/agent-truth` endpoint, CLI, and read-only MCP wrapper for our dashboard with strict scope fencing, `as_of` freshness stamps, and negative-control self-tests."
   - "Audit our existing status MCP server with bounded-agent-truth-api for unbounded payloads, silent `unknown`-to-`ok` coercion, and non-loopback SSRF risks."
