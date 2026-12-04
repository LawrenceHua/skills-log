---
name: generation-fenced-identity-cache
description: Keep a client's cached device or user identity correct across re-pairing, cancellation and retries by fencing every writer with a monotonic generation, isolating coalesced waiters, snapshotting per attempt and reaping whole process groups on timeout.
---

# Generation-fenced identity cache

A paired or signed-in client caches who it is (a device id, a user id). That cache fails silently when the account is re-paired, a request is cancelled or a retry reuses old state. The fix is to fence identity across every `await` and every actor or thread hop.

## 1. Keep the server's ownership checks strict

- Never weaken a server check that refuses another device's resource (for example a cross-device 404) to quiet client noise. Never turn that refusal into an empty 200.
- Remove client-side 404 churn by resolving and validating identity on the client before sending a device-scoped request.

## 2. One monotonic generation guards every writer

1. Keep a `pairingGeneration` counter. Increment it, and clear the cache, on sign-out, forget-token or re-pair.
2. Every code path that writes cached identity (a coalesced resolver, a direct "who am I" call, UI-state helpers) captures the generation before it awaits.
3. All of them write through one guarded setter that requires: generation unchanged, a token still present, the owner's lifetime still active, and the task not cancelled.

A late response from the old pairing then fails the setter instead of overwriting the new identity.

## 3. Coalesced requests: isolate waiters, cancel the shared task last

- Give each caller of a coalesced fetch its own waiter id (a continuation plus a cancellation handler).
- When one waiter cancels, resume only that waiter with `cancelled`. Cancel the shared task only when no active waiters remain.
- A pairing invalidation is the one legitimate reason to cancel the shared task and resume every waiter with `cancelled`.
- Set `shouldReschedule = false` before returning on cancelled, unauthorized, foreign-device, unresolved-identity or unexpected non-404 errors. The deliberate exception is plain offline, which keeps rescheduling so a reconnect is honored without issuing a request.

## 4. Per-attempt snapshots and post-await rechecks

- **Caller:** take one snapshot of cached identity per attempt, including each retry, so a retry never reuses stale pairing state.
- **Actor or network layer:** skip the request (return nil, zero network calls) only when both the origin id and the paired id are non-empty and differ. If the paired id is unknown, allow the call so a legacy fallback still works.
- **Fail closed** on any non-404 identity error: zero further requests.
- **After every await,** re-evaluate the work classification and the ownership boundary before acting on the result.

## 5. Reap process groups on timeout

Heavy gates (evaluation wrappers, test runners) leave stragglers if you only signal the leader.
- Never run two copies of the same heavy gate on one small machine.
- Start children in their own session (`start_new_session=True`). On timeout send `SIGTERM` to the group, poll `killpg(pgid, 0)` until it reports `ESRCH` across a grace window, escalate to `SIGKILL` on the whole group, then confirm no orphan descendants remain. A child that ignores `SIGTERM` reparents to pid 1 and keeps burning memory after the leader exits.

## Verification probe

```sh
python3 - <<'PY'
from typing import Optional

class Actor:
    def __init__(self):
        self.gen, self.token, self.active, self.gets = 1, "A", True, 0
        self.dev: Optional[str] = None
    def repair(self, tok):
        self.gen += 1; self.token = tok; self.dev = None
    def set_identity(self, gen, dev, cancelled=False):
        if gen == self.gen and self.token and self.active and not cancelled:
            self.dev = dev; return True
        return False
    def fetch(self, origin):
        if origin and self.dev and origin != self.dev: return None
        self.gets += 1; return "200:" + str(origin)

a = Actor(); g = a.gen; a.repair("B")
assert not a.set_identity(g, "dev-A") and a.dev is None      # stale pairing rejected
assert not a.set_identity(a.gen, "dev-X", cancelled=True)    # cancelled task rejected
assert a.set_identity(a.gen, "dev-B")                        # current pairing accepted
assert a.fetch("dev-A") is None and a.gets == 0              # foreign origin: zero requests
assert a.fetch("dev-B") == "200:dev-B" and a.gets == 1       # matching origin allowed
print("IDENTITY_FENCING_OK")
PY
```

## Never

- Never write cached identity outside the single guarded setter.
- Never cancel a shared coalesced fetch because one waiter cancelled while others remain.
- Never skip the per-attempt snapshot on retries, or the recheck after an await.
- Never stop reaping when the group leader exits without confirming the group is gone.

## When to use

- Editing a client that caches a paired device or signed-in user and can be re-paired.
- Reviewing coalescing or retry code, actors or thread hops that touch identity.
- Writing timeouts around heavy evaluation or test wrappers.

## How to use

1. Install: copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `generation-fenced-identity-cache` skill by name.

Example prompts:
- "Use generation-fenced-identity-cache to audit every writer of the cached user id in this app and list the ones that bypass a generation check."
- "Use generation-fenced-identity-cache to review this coalesced fetch for waiter cancellation bugs and write the negative-control tests."
