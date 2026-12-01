---
name: llm-provider-outage-triage
description: When a model call hits a rate limit, quota, outage or sign-in error, check login and reset time read-only, hand sign-in walls to a human, and switch to a fallback model openly.
---

# LLM provider outage triage

A failed model call can mean an expired login, an exhausted quota, a provider outage or a bad request. Each needs a different response. Find out which before retrying or switching.

Run every check read-only toward the provider, and never print or copy a credential.

## 1. Login and liveness

Gather evidence without opening any secret:

- Your own recent call receipts (provider, time, exit status, short error). This is the strongest evidence.
- A local usage cache or quota record, if a tool keeps one.
- A model list from a local model server.
- Presence-only authentication checks: a credential file exists, a keychain item exists, or an environment variable name is defined. Do not read the value.

Presence proves very little. If it is the only signal, report the login as unknown.

Record one row per provider:

| Field | Meaning |
|---|---|
| `logged_in` | `true`, `false`, or `null` when it cannot be proven |
| `quota_state` | `ok`, `partial`, `near_limit`, `exhausted`, `down`, `retired` or `unknown` |
| `usage_pct`, `usage_source` | Percent used and where the number came from |
| `reset_at`, `reset_basis` | The reset instant with its time zone, and how you derived it |
| `needs_signin` | A human must sign in |
| `fallback` | The route to use instead |
| `evidence` | What each conclusion rests on, with its age |

Read the evidence age before acting. `down` from an hours-old failure means "the last call failed", which is weaker than "it is down now". A default `ok` with no recent successful call is unproven, so make one small live call before relying on it.

## 2. Usage and reset time

If receipts and caches do not give a reset time, read the provider's usage page. Accept it only from an authenticated page whose final address is HTTPS on a host you listed in advance. Refuse other schemes, embedded credentials, unusual ports and unlisted hosts. If you cannot verify the address, report the reset time as unknown. Do not estimate it.

## 3. Sign-in handoff

A logged-out account, an expired login, a multi-factor prompt or a bot check sets `needs_signin`.

1. Stop at the wall.
2. Tell the owner which provider needs them, why, and how to use the provider's own sign-in flow.
3. Name the fallback you will use meanwhile.
4. Do not retry the page.

List optional logged-out accounts separately. They are spare capacity, not blockers.

## 4. Fallback routing

1. Keep an ordered fallback list per kind of task.
2. A healthy route has a proven login and a quota state of `ok`, `partial` or `near_limit`.
3. Confirm it with a recent receipt or a small live call before sending real work.
4. State which model answered. Never substitute silently.
5. Return to the first choice at its reset time, after one confirming call.

A local model is a useful last resort when no hosted route is healthy and the task suits it.

## 5. Classify unfamiliar errors

- Apply plain matching rules first.
- Scrub the diagnostic of tokens, addresses and paths, and cap it to a short tail.
- Only for an unmatched error, a small local model may return one label from `quota`, `auth`, `outage` or `ok`, enforced by a schema.
- Treat that label as a hint with low confidence. A malformed reply stays `unknown`.
- Rules win whenever they match.

If you monitor continuously, let the first pass set a baseline and act only on newly classified signals. If a scan of receipts is cut off by its time limit, report it as incomplete and keep the previous snapshot.

## Never

- Never bypass or click through a CAPTCHA or multi-factor prompt, or disguise automation to get past one.
- Never print, log or store a token, cookie or key.
- Never mix receipts from accounts you are not allowed to inspect.
- Never loop retries against an exhausted quota.

## When to use

- A model call returns a rate limit, quota or authentication error.
- An agent run produces nothing and the provider may be the reason.
- You need to choose a fallback and know when to switch back.

## How to use

1. Copy the `llm-provider-outage-triage` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the llm-provider-outage-triage skill. My coding agent just hit a limit, so tell me whether it is quota or login, when it resets, and what to use meanwhile."
   - "Use llm-provider-outage-triage to check every model account I use, read-only, and mark anything you cannot prove as unknown."
