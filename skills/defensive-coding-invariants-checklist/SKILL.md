---
name: defensive-coding-invariants-checklist
description: Review dedup hashing, timestamp windowing, outbound fetch and circuit breakers, subprocess and file handling, and numeric thresholds against four paired anti-pattern and invariant checks, each with a negative control that can fail.
---

# Defensive coding invariants checklist

Use this when you write or review deduplication, time-window queries, outbound HTTP, subprocess pipelines, file handling or numeric gates. Each section names a trap, the invariant that prevents it, and a negative control: a test input that must fail in the buggy version.

## 1. Dedup and template hashing must keep meaning

**Trap:** a normalizer such as "replace any digit run with `#`" mangles ISO-8601 timestamps (`2026-12-04T04:41:21Z` becomes `#04t04:#21z`), so boilerplate repeats leak through. The opposite error strips words and numbers that carry meaning, so a real escalation (`STEADY` to `CRITICAL`, free space `72 GiB` to `0.5 GiB`, version `1.0.60` to `1.0.61`) hashes the same as noise and is suppressed.

**Invariant:**
1. Protect meaningful tokens first: low-capacity readings, semantic versions, severity and state words, error words, and the source channel.
2. Then strip ISO timestamps, then remaining benign decimals, then generic digit runs.
3. Do coarse bucketing at the emitter, not in the dedup key. For example bucket high-capacity readings, keep low ones exact.
4. Never strip severity, state, version, error or source words from the key.

**Negative control:** assert that state-change pairs, large-to-tiny capacity pairs, adjacent version pairs and the same message from two sources produce distinct hashes.

## 2. Time-window queries must validate the calendar

**Trap:** SQLite's `datetime('1900-02-31T00:00:00Z')` silently rolls over to March 3. A space-separated timestamp sorts before a `T`-separated one on the same day, so `>=` filters drop rows. Applying SQL `LIMIT` before the time filter lets old backfilled rows hide recent in-window duplicates.

**Invariant:**
1. Stream newest-first in batches (`fetchmany(500)`) instead of a `LIMIT` ahead of the window filter.
2. Parse timestamps strictly in application code against real calendar bounds. Treat malformed or empty values fail-closed.
3. Apply any cap only to in-window rows, and know the tradeoff. A cap bounds memory but can miss older duplicates in an extreme burst. Zero misses requires scanning the whole window or an indexed timestamp column.

**Negative control:** feed the impossible date, mixed separators on one day, 2,000 stale backfilled rows ahead of an in-window pair, and more than 500 unique in-window rows.

## 3. Circuit breakers and outbound fetches need isolation

**Trap:** a generic "HTTP 429" check lets one upstream's rate limit trip a different service's breaker. A fetch follows redirects off the host allowlist. A timeout timer is cleared once headers arrive, so a stalled body read hangs every caller that shares the request. Mocks hide the real client library's retry loops under exhausted quotas.

**Invariant:**
1. Tag error provenance at the port boundary so only a service's own faults trip its breaker.
2. Use `redirect: "error"` (or an equivalent) and verify the canonical origin before fetching. Keep the abort timer armed through the entire body read, clearing it only in `finally`.
3. Match error recovery on the exact code plus explicit subsystem wording. Scrub internals from non-passing health payloads.
4. Smoke-test the deployed preview against real quotas before merging.

**Negative control:** an unrelated upstream 429 leaves the breaker closed. An allowlisted URL that redirects to a foreign host is rejected. A 200 whose body stalls is aborted. A health failure exposes no stack trace.

## 4. Subprocess, file and numeric gates fail closed

**Trap:**
- Consuming a wrapper's JSON stdout without checking the exit code and an explicit ready flag.
- Resolving a path, or walking it with `lstat`, then opening by pathname. `O_NOFOLLOW` protects only the last component, so a parent directory can be swapped between check and open.
- Handing a pathname to another tool after hashing it (a check-then-use window).
- `NaN` slipping past a floor check, because `float("nan") < 10` is false.
- Rounding `11.6` to `12` before a `>= 12` gate.
- Skipping a last-moment UI re-check before a final submit click.

**Invariant:**
1. Require exit code 0 and explicit status fields before trusting stdout JSON.
2. Open each directory component relative to a pinned parent descriptor (`O_DIRECTORY | O_NOFOLLOW`), open the leaf with `O_NOFOLLOW`, confirm a regular file by `fstat`, copy the bytes from that descriptor into a private `0700` staging directory, verify the digest of the staged copy, and give the other tool the staged path.
3. Guard every floor and ceiling with `math.isfinite(x)`, and compare raw unrounded values before display rounding.
4. Re-verify form invariants immediately before the final click.

**Negative control:** non-zero exit with valid JSON fails. A symlinked ancestor, a FIFO or a swapped leaf fails. `NaN`, `+Inf` and `-Inf` fail every floor. `11.6` fails a `>= 12` gate.

## Quick self-check of three silent traps

```sh
python3 -c "
import math, re, sqlite3
assert sqlite3.connect(':memory:').execute(\"SELECT datetime('1900-02-31T00:00:00Z')\").fetchone()[0] == '1900-03-03 00:00:00'
assert (float('nan') < 10.0) is False and not math.isfinite(float('nan'))
assert re.sub(r'\b\d[\d,.:/_-]*\b', '#', '2026-12-04T04:41:21Z').lower() == '#04t04:#21z'
print('TRAPS_REPRODUCED_OK')
"
```

## When to use

- Writing or reviewing alert dedup, log suppression, retention or time-window code.
- Adding an outbound HTTP client with retries, breakers or allowlists.
- Building pipelines that run subprocesses or hand files to other tools.
- Adding numeric thresholds that gate automation.

## How to use

1. Install: copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `defensive-coding-invariants-checklist` skill by name.

Example prompts:
- "Use defensive-coding-invariants-checklist on the alert dedup module and write the four negative-control tests it should pass."
- "Use defensive-coding-invariants-checklist to review this file-ingest function for check-then-use races and unguarded float comparisons."
