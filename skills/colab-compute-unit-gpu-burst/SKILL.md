---
name: colab-compute-unit-gpu-burst
description: Route ephemeral GPU training, rendering, and evaluation jobs onto included Google Colab Compute Units ahead of paid hourly cloud overflow using fail-closed auth preflight, an immutable-snapshot ToS and flag-injection tripwire, detached lease execution, and a periodic external reaper.
---

# Colab Compute Unit GPU burst

When you already pay for a notebook plan with included Compute Units (such as Google Colab Pro or Ultra), running short ML training, 3D rendering, or batch evaluation jobs on hourly cloud GPUs wastes money. Letting an AI agent invoke `google-colab-cli` directly, however, invites four predictable failures: running out of Compute Units across overlapping jobs, accidentally launching Terms-of-Service-violating servers or tunnels, dying on a short tool-shell timeout that leaves a remote GPU orphaned, or triggering interactive OAuth prompts unattended. This method wraps Colab GPU bursts in a fail-closed guard with budget reservation, static script inspection, detached execution, and external reaping.

## 1. Apply a four-tier compute ladder

Route every GPU-eligible job through the cheapest appropriate tier in order:

1. **Local hardware first:** keep CPU, local GPU/Metal, and fast iteration runs on your own machine.
2. **Included Colab Compute Units (ephemeral batch only):** burst short training, rendering, offline research, or batch evaluation jobs through your guarded wrapper before paying hourly cloud rates.
3. **Paid hourly cloud GPU overflow:** escalate to rented hourly GPUs only when monthly Compute Unit headroom (used + active reserved) is exhausted or the job requires a persistent runtime beyond notebook limits.
4. **Dedicated cloud GPU hosting for production APIs:** never host always-on HTTPS services, webhooks, or public endpoints on Colab notebooks. Deploy production APIs to a proper managed GPU service (such as Cloud Run GPU) after checking regional quota read-only.

## 2. Maintain conservative Compute Unit and lease caps

Map supported GPU shapes (`T4`, `L4`, `A100`, `G4`, `H100`) to conservative planning rates and default maximum lease durations, treating live `colab usage` output as authoritative once signed in:

| GPU | Typical VRAM | Example planning cap | Extended cap (explicit review) | Notes |
| --- | --- | --- | --- | --- |
| `T4` | 16 GB | `180 min` | `360 min` | Supports high-RAM option |
| `L4` | 24 GB | `180 min` | `360 min` | Single high-RAM shape |
| `A100` | 40/80 GB | `120 min` | `240 min` | Supports high-RAM option |
| `G4` | 96 GB | `120 min` | `180 min` | Require explicit budget review over `120 min` |
| `H100` | 80 GB | `60 min` | `120 min` | Short bursts only |

- **Reserve worst-case units before launch:** compute `rate_cu_per_hour * (max_minutes / 60)` and verify `used_cu + active_reserved_cu + job_cu <= monthly_budget` under a lock before starting a session.
- **Require human approval for upgrades or purchases:** never invoke paid unit top-ups (`colab pay`) or extended leases past the default cap without explicit human sign-off.

## 3. Fail closed on authentication and interactive MCP access

1. **Probe readiness non-interactively:** run auth and usage checks with `BROWSER=/usr/bin/true` (or an equivalent non-browser sentinel) so an unattended agent never hangs waiting on a browser login window. If not signed in, return a clear `NEEDS_OWNER_LOGIN` status and exit non-zero before allocating anything.
2. **Keep interactive login strictly human-driven:** `google-colab-cli` triggers interactive OAuth2 consent lazily on first `colab sessions` or `colab usage` (or uses `gcloud auth application-default login` with the required scopes for headless ADC). Note that `colab auth` injects credentials into a *remote* VM kernel rather than authenticating the local CLI. Have the account owner complete sign-in directly; never automate OAuth consent or copy browser cookies.
3. **Isolate interactive notebook MCP servers:** if you stage a Colab MCP server for interactive notebook sessions, pin it to an exact commit SHA, activate it only after owner login, and use it only during human-supervised browser sessions — never let unattended agents route around the budget and ToS guard through an unrestricted MCP server.

## 4. Run a pre-execution static tripwire on an immutable snapshot

Treat your wrapper's static check as a defense-in-depth tripwire (not a replacement for OS sandboxing) and eliminate TOCTOU swaps between scanning and execution:

1. **Read once safely:** open the target script with `O_NOFOLLOW`, verify it is a regular file with `st_nlink == 1` (rejecting symlinks and hardlinks) and within a strict size cap (for example `<= 2 MiB`), and read its bytes once.
2. **Normalize and scan before launch:** apply Unicode NFKD and homoglyph folding, then refuse execution (dedicated exit code) if the script contains:
   - Terms-of-Service violations: web servers or reverse tunnels (`uvicorn`, `streamlit`, `code-server`, `0.0.0.0`, `ngrok`, `cloudflared`, `socat`, `share=True`, `ssh -R`), CI runners, or cryptocurrency miners.
   - Raw credentials, API keys, `.env` reads, or forbidden workspace/production paths.
   - Any live order-execution or production-mutation endpoints when running offline research or shadow evaluations.
3. **Block CLI option injection:** pass `--` before the script path when invoking the CLI, and explicitly reject forwarded script arguments that smuggle wrapper flags such as `--keep`, `--env`, `--gpu`, `-s`, or `--timeout`.
4. **Execute from a private immutable snapshot:** write the verified bytes to a new `0600` file opened with `O_EXCL` and execute *that* snapshot rather than the original path.

## 5. Enforce detached execution and external reaping

Interactive agent tool calls often have `2–10 minute` timeouts; if the shell kills your wrapper mid-run, the remote Colab runtime keeps consuming Compute Units.

1. **Dry-run first:** run the guard in `--dry-run` mode to verify auth status, worst-case CU reservation, and static tripwire pass before launching.
2. **Launch detached:** run `--execute` inside a detached session (`tmux new-session -d -s gpu-burst "<guard> run ... --execute"`) or a background job supervisor that handles `SIGINT -> SIGTERM -> SIGKILL` and explicitly calls `colab stop` on exit or deadline expiry.
3. **Pull datasets safely inside the script:** fetch authorized non-sensitive datasets from object storage inside the guarded job instead of bypassing the wrapper with raw `colab upload` or `colab new`.
4. **Run an independent periodic reaper:** schedule a lightweight job every 5 minutes on your local machine to check active lease records, terminate any runtime past its wall-clock deadline (`colab stop`), and book its conservative Compute Units into the local usage ledger.
5. **Prove the guard with a self-test:** verify negative controls proving that missing login refuses execution, a ToS-violating or secret-bearing script is rejected, `--keep` / `--env` flag injection is blocked, symlink/hardlink inputs are refused, and an expired lease is reaped.

## Never

- Never run interactive OAuth login, copy browser cookies, or call `colab pay`, `colab drivemount`, or `colab url --open` unattended.
- Never bypass the guard wrapper with raw `colab new`, `colab exec`, `colab upload`, or `colab ssh` for unattended jobs.
- Never launch a long GPU burst inside a short-timeout foreground agent tool call without detached supervision and an external reaper.
- Never host web servers, public proxies, tunnels, CI runners, or production APIs on Colab runtimes.
- Never pass unverified symlinks, hardlinks, `..` path traversals, raw secrets, or `--keep`/`--env` option injections into remote scripts.

## When to use

- Bursting ephemeral ML training, batch evaluation, or 3D rendering jobs onto included Google Colab Compute Units before spending on hourly cloud GPUs.
- Wrapping `google-colab-cli` for safe use by coding agents without risking ToS violations, runaway Compute Unit drain, or orphaned runtimes.
- Auditing an agent's GPU workflow for missing budget reservations, interactive OAuth hangs, or script-injection paths.

## How to use

1. Copy the `colab-compute-unit-gpu-burst` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `colab-compute-unit-gpu-burst` skill by name.
3. Example prompts:
   - "Use the colab-compute-unit-gpu-burst skill to build a fail-closed guard wrapper around `google-colab-cli` with CU budget reservation, an immutable-snapshot ToS/secret tripwire, and a 5-minute lease reaper."
   - "Use colab-compute-unit-gpu-burst to plan and dry-run a 60-minute `L4` evaluation burst on `eval_batch.py`, then launch it detached once checks pass."
