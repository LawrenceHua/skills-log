---
name: split-brain-safe-cloud-failover
description: Keep unattended local automations resilient when your primary machine goes offline or runs low on disk/swap by routing workloads across five explicit tiers with a real Compare-and-Swap lease authority, signed hold mirrors, zero-HTTP scale-to-zero workers, and strict non-retry on ambiguous outward effects.
---

# Split-brain-safe cloud failover

When personal or small-team automations run primarily on one workstation, an outage, reboot, low-disk pause, or swap storm either halts everything or tempts operators into naive cloud mirrors that fire duplicate posts, emails, or spend when the primary machine reconnects. This methodology defines a five-tier failover fabric that degrades gracefully, enforces hard workload-to-tier walls, and makes split-brain double execution structurally impossible.

## 1. Define the five-tier failover fabric and hard tier walls

Assign each tier an explicit role and hard technical restrictions before writing any routing code:

| Tier | Role | Hard guardrail |
| --- | --- | --- |
| **Tier 1: Primary workstation** | Default local writer (`$0`) | Marked degraded below disk floor (e.g. `< 20 GiB`) or above swap cap (e.g. `>= 88%` or `>= 8 GiB`); always boots `QUIESCED` after an offline gap |
| **Tier 2: Secondary LAN host** | Backup local compute (`$0`) | Fail-closed `UNREACHABLE` when asleep or unreachable; never assumed live |
| **Tier 3: Ephemeral batch GPU** | Included/prepaid batch render or ML eval | Strictly batch compute with staged inputs only; **never** web servers, tunnels, CI runners, publishing, live trading, browser cookies, full cloud mounts, or long-lived secrets; enforce daily quota cap + safety floor |
| **Tier 4: Zero-HTTP scale-to-zero worker** | Cloud worker for outward or scheduled tasks (`$0` idle) | **No public HTTP service** (eliminates scanner wakeups and proxy idle-kills mid-effect), `restart = never`, triggered explicitly via control-plane API and exits on completion; hard monthly spend warn/stop caps |
| **Tier 5: Scheduled CI watchdog + immutable object store** | Heartbeat monitor and artifact transport | Scheduled cron with `run_attempt == 1` guard and SHA-pinned actions; object storage / cloud drive holds **immutable `objects/<sha256>` blobs only** — never mutable locks |

## 2. Classify every workload with explicit tier ceilings

Map each automation domain to its allowed failover sequence and invariant stops:

1. **Heavy batch render / ML evaluation:** `Primary -> Ephemeral batch GPU -> Paid overflow GPU`. Paid overflow requires **verified quota exhaustion** plus an explicit daily spend cap — an auth, CLI, or telemetry read error on the included tier must **never** escalate to paid cloud spend.
2. **Outward publishing / notifications:** `Primary -> Zero-HTTP scale-to-zero worker / CI` consuming immutable `objects/<sha256>` artifacts plus cryptographic approval/gate receipts. Never run outward publishing on ephemeral notebook GPUs.
3. **Interactive / logged-in browser workflows:** Never copy logged-in local browser cookies to cloud tiers; fail over only official API/OAuth tasks, and freeze human-only final-submit pauses as immutable code constants across every tier so no remote manifest can override them.
4. **State & storage snapshots:** Read immutable objects in cloud tiers with zero remote deletion rights. Export local SQLite databases only via the SQLite backup API or `VACUUM INTO` followed by `PRAGMA integrity_check`.

## 3. Prevent split-brain with a real CAS lease authority (never cloud drive)

Cloud drives and many object stores lack atomic Compare-and-Swap (CAS) or permit duplicate filenames, making them unsafe for distributed locks.

1. **Use one strong-CAS authority:** for example a private, workflow-free Git repository (or conditional-write KV/DB) owning two ref namespaces:
   - **Domain leases (`refs/heads/lease/<domain>`):** updated strictly via non-fast-forward (`force=false`) monotonic `epoch` increments, carrying a lease TTL (e.g. `900 s`), quiesce window (`600 s`), takeover grace (`300 s`), and timestamps anchored to the authority's HTTP `Date` header rather than local wall clocks.
   - **Immutable effect receipts (`refs/tags/effect/<effect_key>`):** record `INTENT -> DONE | UNKNOWN`. Once an outward side effect enters `UNKNOWN` (e.g. network drop after request dispatch), **never auto-retry it**; require external reconciliation or human clearance.
2. **Fence local rehearsal locks:** a local `flock` store is strictly single-host rehearsal-only. Refuse live cross-host outward claims whenever the remote CAS authority is unwired or unreachable.
3. **Enforce primary-host reconnection quiescing:** when the primary machine returns from an outage:
   - Boot in `QUIESCED` mode (zero local writes or outward dispatches).
   - Fetch remote leases, effect receipts, and hold state.
   - Import all cloud `DONE` receipts and mark any local unreceipted in-flight work as `UNKNOWN`.
   - Wait until active cloud leases expire plus the takeover grace window before claiming `epoch + 1`.

## 4. Replicate stop switches with a signed, tamper-evident hold mirror

A cloud worker must never execute an outward action that the operator halted locally.

1. Mirror local `STOP` / `HALT` state as an **HMAC-SHA256 signed JSON document** carrying:
   - Monotonic `seq` counter
   - `prev_sha256` chain hash and `payload_sha256`
   - Explicit expiration TTL (tight for outward side effects, e.g. `15 minutes`; longer for private batch compute, e.g. `24 hours`).
2. Verify signatures strictly against a protected `0600` local/secret key file.
3. **Fail closed on every anomaly:** a missing, expired, unsigned, tampered, or rolled-back (`seq < watermark`) hold mirror defaults immediately to `HOLD`. Persist verified higher-`seq` watermarks even when the current claim is refused so an attacker or stale cache cannot replay an older un-halted snapshot.

## 5. Assign distinct non-zero exit codes and test every refusal path

Never map a refusal or ambiguous state to exit code `0`. Reserve explicit codes so callers, watchdogs, and CI workflows distinguish failure classes cleanly:

- `0`: ready / executed cleanly
- `5`: tier terms-of-service or workload-wall refusal
- `10`: active hold or stale/invalid hold mirror
- `11`: lease unavailable or stale epoch
- `12`: duplicate effect or scheduler retry (`run_attempt > 1`)
- `13`: ambiguous `UNKNOWN` outward outcome (do not auto-retry)
- `14`: budget cap exceeded, unknown spend, or included-tier telemetry read error
- `15`: missing local dependency or unwired live runner
- `75`: hard tenant/scope/governance isolation refusal

Keep staging and probing strictly dry-run until every refusal exit code is proven with unit tests and negative controls, and gate live cloud deployments behind explicit human approval.

## Never

- Never store mutable lease locks on Google Drive or any backend without atomic Compare-and-Swap.
- Never auto-retry an outward side effect whose prior attempt ended in `UNKNOWN`.
- Never put an HTTP ingress on a scale-to-zero failover worker that performs side effects.
- Never escalate an auth, CLI, or read error on an included compute tier into paid cloud GPU spend.
- Never copy local browser cookies, raw secrets, or restricted tenant data into cloud failover tiers, and never allow a cloud manifest to clear a local stop/pause switch.

## When to use

- Designing cloud failover so unattended local automations survive workstation outages, low disk, or swap pressure.
- Auditing a multi-host or local-plus-cloud automation setup for split-brain double execution or stale halt-switch bypasses.
- Adding fail-closed budget stops, CAS leases, and signed hold mirrors to scheduled cloud workers.

## How to use

1. Copy the `split-brain-safe-cloud-failover` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `split-brain-safe-cloud-failover` skill by name.
3. Example prompts:
   - "Use the split-brain-safe-cloud-failover skill to design a Git-ref CAS lease store, HMAC-signed hold mirror, and reconnection quiesce protocol for our local-to-cloud worker failover."
   - "Audit our fallback worker configuration with split-brain-safe-cloud-failover for HTTP wake surfaces, duplicate-effect retries, and error-to-paid-spend escalation bugs."
