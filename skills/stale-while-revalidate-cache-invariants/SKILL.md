---
name: stale-while-revalidate-cache-invariants
description: Design and review stale-while-revalidate caches with a last-known-good copy so background churn never causes a thundering herd, the fallback copy never silently expires, manual refreshes cannot be overwritten by old workers, and tenant or policy changes apply at once.
---

# Stale-while-revalidate cache invariants

Use this when you write or review a cached read path that serves a last-known-good (LKG) copy while a background worker refreshes it. Five failure modes recur. Each has an invariant to enforce and a negative control that proves it.

## 1. Separate background churn from interactive writes

**Trap:** every cached view is keyed on one global revision (database file modification time, a write-ahead-log marker). One background write then invalidates every view at once, and every client rebuilds together. The result is a herd of slow rebuilds, timeouts and retries that double the load. A bare `MAX(rowid)` revision also misses edits and deletes below the maximum on tables that are not append-only.

**Invariant:**
1. Split the revision into strict interactive fields (what a user just wrote or asked for) and background-churn fields (global log, unrelated feeds, rosters).
2. Use `MAX(rowid)` only for strictly append-only tables. For mutable rows, use a parameterized per-entity digest of content, count and `updated_at`.
3. Serve the LKG copy (fast, bounded age) plus one single-flight background refresh only when every strict field matches.
4. When any strict field changes, bypass the stale copy and load fresh. Never hide a user's own write behind a staleness window.

**Negative control:** change only background fields, and expect the LKG copy with at most one refresh. Append to an interactive table, edit a row below the max id, or delete one, and expect fresh data immediately.

## 2. Do not let the LKG copy expire on a timer you forgot to refresh

**Trap:** background refreshes update the payload but not the entry's timestamp `t0`. `max_age` seconds after first warm-up the entry looks cold even under steady traffic. A rescue branch that checks only `key in cache` then sees "has an entry, not warm" and skips the inline rescue, so users get an error.

**Invariant:**
1. A successful refresh updates the payload and a monotonic `t0` together, under the same lock hold, after rechecking the full version tuple. A rejected snapshot must never bump `t0`.
2. Every lookup and rescue gate tests freshness (`0 <= now - t0 <= max_age`) and a matching policy and service, never bare key presence.

**Negative control:** advance a fake monotonic clock past `t0 + max_age` across valid refreshes and expect the entry to stay warm. Plant an expired entry and expect the inline rescue to run, not an error.

## 3. Rescue expired entries without a second herd

**Trap:** when the rescue path finds every in-flight slot held by other slow queries, it either returns "loading" (starving unrelated views) or runs an unbounded direct load (a second herd).

**Invariant:** fall through to a per-key, single-flight, coalesced, timeout-capped synchronous load governed by its own concurrency cap, run outside cache locks.

**Negative control:** fill all in-flight slots with unrelated slow work, then send concurrent requests for one expired key. Expect exactly one direct load. Send a burst of distinct expired keys and expect the rescue cap to hold.

## 4. Manual refresh must bump an epoch and evict

**Trap:** only the HTTP `refresh=1` handler bumps the scope epoch. A slow in-flight worker started before the refresh finishes later and overwrites the fresher snapshot. Bumping the epoch without evicting the old entry also lets the next read return the old snapshot.

**Invariant:** every refresh entry point (HTTP and direct library call) atomically increments the scope epoch and evicts that scope's entries under one lock hold before building. Publication rejects any worker whose captured `(epoch, query sequence)` is older than current.

**Negative control:** start a slow worker at epoch 1, trigger a manual refresh (epoch 2), and read again. The read must not return the old snapshot, and the epoch-1 worker's late publish must be rejected.

## 5. Revalidate policy and tenant on every entry point

**Trap:** policy is rechecked in the HTTP wrapper, while direct library callers use a short-lived cached policy shortcut. Releasing locks between the final check and the cache write opens a check-then-write window that leaks one tenant's data to another.

**Invariant:**
1. Revalidate policy and tenant on HTTP and direct entry points alike. Allow no unvalidated shortcut on the direct path.
2. Run loaders outside locks. Take locks in one fixed order (for example outer response lock, then inner cache lock). From the final re-verification of `(policy, policy cache, service, generation, writer count, epoch, query sequence)` until both payload and `t0` are published, release nothing. On any mismatch, abort without touching the cache.

**Negative control:** flip the policy or tenant, or start a writer, mid-load and immediately before publication, on both paths. Expect no cross-tenant data, no stale publish and no lock-order inversion.

## Review table

| Surface | Required invariant | Must-have negative control |
|---|---|---|
| Revision split | strict interactive vs background fields; digest for mutable rows | background churn stays on LKG; edit below max id bypasses it |
| Expiry | refresh `t0` with the payload; gate on freshness plus identity | steady refresh survives past `max_age`; expired entry still rescues |
| Capacity rescue | per-key single-flight, separate cap | saturated slots plus expired key coalesce to one load |
| Manual refresh | epoch bump plus eviction before build | slow old worker rejected |
| Policy and locks | revalidate everywhere; hold lock order through publish | policy flip mid-load aborts publish |

## Quick reproducer for the first two traps

```sh
python3 -c '
lkg = {"v": {"t0": 0.0, "policy": "p1", "val": "old"}}
now, max_age = 120.0, 90.0
bug = "v" in lkg
warm = lambda k, p: (e := lkg.get(k)) is not None and 0 <= now - e["t0"] <= max_age and e["policy"] == p
assert bug is True and warm("v", "p1") is False   # presence is not freshness
lkg["v"]["t0"] = now
assert warm("v", "p1") is True and warm("v", "p2") is False
print("OK")
'
```

## When to use

- Building or auditing cached read paths, view caches, snapshot caches or SQLite-backed dashboards with a background refresher.
- Seeing periodic burst errors that line up with an unrelated background write.
- Reviewing multi-tenant APIs that have both an HTTP route and a direct library entry point.

## How to use

1. Install: copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `stale-while-revalidate-cache-invariants` skill by name.

Example prompts:
- "Use stale-while-revalidate-cache-invariants to review `src/cache/views.py` and list which of the five invariants it breaks, with a negative-control test for each."
- "Use stale-while-revalidate-cache-invariants to explain why our dashboard returns 503 about ninety seconds after a quiet start, and propose the smallest fix."
