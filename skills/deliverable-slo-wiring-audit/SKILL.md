---
name: deliverable-slo-wiring-audit
description: Enforce a 99% live deliverable SLO across HTTP services, scheduled jobs, multi-CLI MCP configs, local indexes, and output pipelines using a strict four-state taxonomy, zero-LLM-cost raw-artifact probes, HOME-spoof-resistant boundary checks, and all-age open-gate scanning.
---

# Deliverable SLO and end-to-end wiring audit

Progress reports, agent chat updates, and exit-0 wrapper scripts are not working deliverables. Multi-agent setups routinely look green on summary dashboards while secondary CLIs have zero MCP servers configured, scheduled jobs redirect logs away from the scheduler's stdout file, stage-2 outputs lag behind fresh stage-1 JSON, or unresolved human approval cards silently age out of a 24-hour scan window. This methodology enforces a strict, zero-LLM-cost, four-state deliverable SLO backed by raw-artifact probes.

## 1. Classify every item into exactly four states

Never count unknown, stale, empty, unobserved, or unwired components as passing:

| Status | Meaning | Counts toward ungated 99% SLO? |
| --- | --- | --- |
| **`LIVE-WORKING`** | Live probe confirms HTTP 200 + positive health contract + distinctive content, fresh schema-valid index/output within SLA, valid MCP wiring, reconciled CI checks, and zero open/corrupt governance gates | **Pass** (numerator & denominator) |
| **`WIRED-DEGRADED`** | Component exists but fails live truth: non-200 or WAF/CAPTCHA `403`, degraded/empty/`ok: null` JSON, parked HTML, stale/corrupt SQLite or JSONL, unobserved job (`NOPLIST`, `LOG-NEVER-WRITTEN`, `STALE-QUIET`, `UNKNOWN-NO-CADENCE`), red/unreconciled CI, open/corrupt approval card of **any age**, or pinned-policy hash mismatch | **Fail** (denominator only) |
| **`GATED-BY-OWNER-HOLD`** | Strictly reserved for verified SHA-256-pinned hold sentinels (`STOP`, `HALT`, `RECLAIM_IN_PROGRESS`) and verified non-future complete guard exits (`start..end` matched within SLA window) | Excluded from ungated denominator; tracked separately |
| **`PAPER-ONLY / UNWIRED`** | Missing config, `0` MCP servers configured, absent output artifact, or a written plan/report with no live wired consumer | **Fail** (denominator only) |

Require `--strict` mode to exit non-zero whenever the ungated SLO drops below target (e.g. `< 99.0%`) OR boundary filtering fails.

## 2. Audit five independent pillars read-only at zero LLM cost

Build one read-only probe script (no side effects, no card staging) covering all five pillars:

1. **HTTP endpoints (public sites, cloud APIs, loopback services):**
   - Run one shared URL/host validator on the initial URL **and every redirect hop** (scheme, host allowlist, loopback-vs-public IP, and scope checks).
   - Decode responses as strict UTF-8, require distinctive app content markers (rejecting parked or expired-domain templates), and enforce a **positive health-contract allowlist** (`ok === true` whenever an `ok` key exists — never rely on a denylist that misses `ok: null` or novel error strings).
   - Never bypass Cloudflare, WAF, or CAPTCHA `403` responses; report the exact HTTP status cleanly as degraded or blocked.
2. **Scheduled jobs (cron / launchd / systemd):**
   - Validate a non-empty scheduler inventory and account for every job (`healthy + explicitly_exempt_nolog + non_healthy == total`).
   - Catch **log-redirection mismatches**: when a job writes to its own log file, scheduler stdout stays at `0` bytes and looks dead. Verify the actual consumer log and require a complete, non-future `start..end` run block before classifying a guard exit as intentionally gated.
   - Emit one `WIRED-DEGRADED` finding per unobserved or failing job; keep warning breaches (such as bandwidth or quota guards) inside the ungated denominator.
3. **Multi-CLI MCP / tool wiring:**
   - Inspect the canonical config file for **every** AI CLI installed on the machine (not just the primary CLI), because a green check on CLI #1 often hides `0` servers in CLI #2 or #3.
   - Validate URL, hostname, and port syntax strictly inside `try/except ValueError` (reject malformed IPv6, whitespace hostnames, invalid ports, disabled stubs, and empty `{}` entries without printing secrets).
   - Label each check honestly as `config_validated_only` versus `config_and_cli_authoritative` / live transport probe so static config validity is never confused with remote reachability.
4. **Local indexes and state stores:**
   - Open SQLite stores read-only (`?mode=ro`), run `PRAGMA quick_check`, and verify the primary data table is non-empty (not just a metadata table).
   - Parse every line of JSONL ledgers as strict UTF-8 JSON (catching mid-file truncation or corrupt rows).
   - Validate exact schema version, scope label, and parsed `updated_at` timestamp freshness.
5. **Multi-stage outputs and all-age open approval gates:**
   - Validate every downstream stage of multi-step pipelines (for example confirming stage-2 audio/media matches stage-1 JSON's exact calendar date, schema ID, chapters, and non-zero byte count).
   - Reconcile CI totals after scope filtering and reject malformed or duplicate rows.
   - Scan pending human approval / decision cards via directory iteration across **all ages** — never restrict by `mtime >= 24h`, which lets forgotten open cards silently age out to green. Always pass `--no-stage-card` (or equivalent dry-run flag) during read-only policy checks so audits never leak live cards.

## 3. Harden the audit probe itself against four silent failure modes

1. **Prevent `HOME`-spoof hold bypasses:** never resolve hold sentinels or load dynamic boundary checkers from ambient `$HOME`. Anchor security paths to the OS account directory (`pwd.getpwuid(os.getuid()).pw_dir`) and pass explicit clean environments to child subprocesses.
2. **Enforce terminal invalidation on boundary-checker failures:** load restricted-scope filters dynamically with zero hardcoded private literals; if a required boundary checker fails to load or raises at runtime, halt probing immediately and return a fixed, text-free fail-closed schema (`scope_filtered: false`, `overall_slo_met: false`, `pillars: {}`).
3. **Pin active hold files by SHA-256:** do not treat any non-empty file named `STOP` as a valid owner hold; compare against a pinned SHA-256 digest and treat pinned-policy mismatches (`KERNEL_PIN_MISMATCH`) as `WIRED-DEGRADED` until audited and resolved.
4. **Ship non-tautological offline self-tests:** every SLO probe must support `python3 -OB <probe> --selftest` (zero bare `assert`s that `-O` strips) running hermetic positive and negative controls that prove every failure mode fails loudly without mutating live state.

## 4. Remediate and roll back without unbacked deletes or collisions

- Back up existing files before edits (`cp -p F F.bak-<UTC>`) and swap executable scripts atomically (`.tmp.$$` -> `chmod 0755` -> syntax check -> `mv -f`).
- When rolling back multi-target wiring (binaries, skills, symlinks across multiple CLIs), quarantine removed artifacts using `mv -n` into distinct per-surface subdirectories (e.g. `quarantine-<UTC>/{bin,configs,cli-links/{cli-a,cli-b}}/`) so identical basenames never overwrite each other, regenerate downstream indexes, and append a rollback record to append-only ledgers rather than overwriting history.

## Never

- Never report `LIVE-WORKING` or `VERIFIED` from a builder self-check, stale summary, exit-0 wrapper, unobserved scheduler job, or primary-CLI-only check.
- Never run a read-only policy check without disabling live card/alert emission (`--no-stage-card`).
- Never scan open approval or alert queues with a 24-hour `mtime` cutoff that lets stale unresolved items turn green.
- Never resolve hold sentinels or security filters from an unanchored ambient `$HOME`.
- Never bypass WAF/CAPTCHA `403`s or silently re-pin a drifted policy hash without audited review.

## When to use

- Running an end-to-end health and wiring audit across sites, background jobs, multi-CLI MCP configs, local indexes, and output pipelines before calling a wave of agent work done.
- Investigating why a dashboard looked green while a secondary CLI, downstream artifact, or scheduled job was silently broken.
- Hardening an existing SLO probe against `HOME`-spoofing, card leaks, parser differentials, and fake-green self-tests.

## How to use

1. Copy the `deliverable-slo-wiring-audit` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `deliverable-slo-wiring-audit` skill by name.
3. Example prompts:
   - "Use the deliverable-slo-wiring-audit skill to build a zero-LLM-cost `--strict --json` probe across our HTTP endpoints, scheduled jobs, multi-CLI MCP configs, SQLite indexes, and output artifacts with offline negative-control self-tests."
   - "Audit our existing status script with deliverable-slo-wiring-audit for 24-hour open-card blind spots, `HOME`-spoofable hold paths, and parser-vs-runtime health mismatches."
