---
name: adversarial-parser-and-runtime-invariants
description: Apply eleven production-hardened invariants across recursive transforms, auth and batching, DOM/URL/ZIP/PNG security, streaming body and JSON depth limits, concurrent refund conservation, monotonic HTTP deadlines, FFmpeg thread caps, reasoning-model token floors, and narrow mobile CSS grids, each paired with a failing negative control.
---

# Adversarial parser and runtime invariants

Standard unit tests check the happy path and miss subtle production bugs: a permanent visited set that corrupts shared DAG objects, a PNG chunk check defeated by 7-bit ASCII masking, a chunked request that bypasses `Content-Length`, a failed in-flight call that resurrects refunded prepaid credits, or a trickled HTTP response that outlives per-read timeouts. Apply these invariants when writing or reviewing parsers, web APIs, billing code, media pipelines, LLM wrappers, and responsive grids.

## 1. Linear sanitization and active-ancestor cycle unwind

- **Trap:** Nested-quantifier regexes backtrack super-linearly (ReDoS) on crafted strings. In recursive object or array transforms (such as stripping `undefined` keys), tracking visited nodes in a permanent `WeakSet` treats shared acyclic references (DAGs) as cycles and drops legitimate data on the second visit.
- **Invariant:** Replace backtracking regexes on untrusted text with bounded `O(n)` scanners. Track only *active recursion ancestors* in a `WeakSet`, removing each node in `try { ... } finally { ancestors.delete(value); }`. Shared acyclic objects and arrays remain intact at every occurrence while true ancestor cycles terminate cleanly.
- **Negative control:** Feed an object containing two references to the same nested object and array alongside a true self-cycle (`cyclic.self = cyclic`). Assert both shared references retain all cleaned fields while the cycle terminates without throwing.

## 2. Verified auth, resource-ID hygiene, no-store caching, and batch chunking

- **Trap:** Binding an email claim to private account state without checking `emailVerified === true` allows account takeover on unverified sign-ups. Unvalidated resource IDs containing `/` or `..` traverse document paths on update or delete routes. Private API responses without `Cache-Control: no-store` linger in shared proxies or browser caches. Batch writes or user-data deletes over a datastore's hard operation limit (for example 500 ops in Firestore) fail atomically partway through cleanup.
- **Invariant:** Require `emailVerified === true` on verified auth tokens before binding private state; reject path separators (`/`, `\`, `..`) in resource IDs before any store lookup; attach `Cache-Control: no-store` to all authenticated user-data endpoints (`GET`, `POST`, `DELETE`); chunk every batch write or delete strictly to the store's hard cap (`<= 500` ops per commit).
- **Negative control:** Assert an unverified email token returns `403`, an ID containing `/` is rejected before hitting the database, authenticated endpoints emit `Cache-Control: no-store`, and a `505`-op delete commits cleanly in `[500, 5]` chunks.

## 3. Untrusted DOM, encoded URL traversal, strict ZIP, and strict PNG parsing

- **DOM text:** Never interpolate untrusted webpage `textContent` into `innerHTML` (even inside browser extensions or text formatters). Construct elements strictly with `createDocumentFragment`, `createElement`, `createTextNode`, and `textContent`.
- **Encoded URL traversal:** Before building asset or media URLs, reject percent-encoded traversal and null/double-encoding (`/%(?:2e|2f|5c|00|25)/iu`), dot segments before query or fragment delimiters (`/(?:^|\/)\.\.?(?:\/|\?|#|$)/u`), dot segments in parsed `url.pathname`, and raw-versus-normalized path mismatches.
- **Strict ZIP parity and zip-bomb caps:** Verify local-header and central-directory agreement on `flags`, `method`, `crc`, `compSize`, `uncompSize`, and `name`. Allow only safe general-purpose bit flags (for example `{0, 0x0800}`, rejecting encryption bit 0 and data-descriptor bit 3). Require `cdEnd === eocdOffset` (zero unparsed gap bytes) and `cursor === cdEnd`. Enforce per-entry and total `maxOutputLength` caps *before* calling raw inflate. When inspecting extension archives, enforce an allowlist on sensitive manifest keys (`host_permissions`, `web_accessible_resources`, `externally_connectable`, `content_scripts[].matches`).
- **Strict PNG chunk walking:** Walk chunks sequentially from byte offset 8, verifying `offset + 12 <= buf.length`, `len <= 0x7fffffff`, and `len <= buf.length - offset - 12`. Decode the 4-byte chunk type with `latin1` — **never** `ascii`, which masks bit 7 and lets bytes `0xC1..0xC4` alias `ABCD`. Verify IEEE CRC-32 on every chunk; reject unsafe metadata chunks (`tEXt`, `iTXt`, `zTXt`, `iCCP`) by exact chunk type; reject duplicate `IHDR` (`chunkIndex !== 0`) and non-consecutive `IDAT` after an intervening chunk; require a zero-length `IEND` ending at exact `offset + 12 === buf.length`.
- **Negative controls:** Run DOM formatting in JSDOM against `<img src=x onerror=...><script>...</script>`; test `..%2f`, `..%5c`, `%252e%252e%252f`, `..?x=1`, and `..#frag`; inject ZIP CD-to-EOCD gap bytes and an oversized compressed payload; inject a `tEXt` chunk, high-bit `0xC1..0xC4` chunk types, duplicate `IHDR`, split `IDAT`, and trailing bytes after `IEND`.

## 4. Streaming `413` body caps, `O(n)` JSON depth limits, and pre-rounding buckets

- **Trap:** Checking `Content-Length` alone misses chunked request bodies. Passing deeply nested brackets (`"[" * 2000 + "]" * 2000`) into `json.loads` crashes Python 3.11 with `RecursionError`. Rounding floats before bucket classification shifts boundary values (such as `0.004`, `1.004`, `3.004`) across priority tiers.
- **Invariant:** Validate `Content-Length` upfront AND consume request bodies incrementally from the stream, aborting with HTTP `413` as soon as cumulative bytes exceed the limit. Run an `O(n)` string-escape-aware nesting-depth scanner (counting brackets only outside quoted strings and honoring `\"` escapes, capped at `<= 32`) before `json.loads(..., parse_constant=reject_non_finite)` and map `RecursionError` to `422`. Classify numeric buckets strictly on raw unrounded floats before display rounding.
- **Negative controls:** Stream a chunked body exceeding the byte limit and assert mid-stream `413`; send `"[" * 2000 + "]" * 2000` and `NaN` and assert `422`; send a valid JSON string containing 200 brackets inside quotes and assert `200`; test `0.004`, `1.004`, and `3.004` against bucket boundaries.

## 5. Concurrent-refund credit conservation and unconditional invoice dedup

- **Trap:** When an in-flight API call reserves prepaid pack credits and a full refund lands before the call fails (`503`), the failure handler restores the reserved credits, resurrecting refunded balance. Likewise, delayed or replayed `invoice.paid` (`subscription_create`) webhooks can double-credit accounts across state transitions (`active`, `trialing`, `past_due`, `canceled`).
- **Invariant:** Track a monotonic `refund_epoch` on the entitlement record and log any unclawed refund shortfall under `epoch + 1`. Capture `reservation_epoch` when reserving credits; on failure rollback, absorb shortfalls strictly where `epoch > reservation_epoch` before restoring pack credits so pre-refund reservations cannot resurrect balance without docking newer post-refund packs. Deduplicate initial checkout-credited `subscription_create` invoices unconditionally before renewal paths across all subscription states, and fence stale events against the latest terminal event timestamp, subscription ID, and tier-downgrade rules.
- **Negative controls:** Simulate an in-flight credit reservation + 100% pack refund + `503` rollback and assert final balance is `0`; replay a delayed `subscription_create` invoice after cancel or upgrade and assert `credits_delta == 0`.

## 6. Monotonic end-to-end HTTP deadlines and ownership transfer

- **Trap:** Per-read socket timeouts reset whenever a peer trickles one byte at a time, allowing stalled headers or chunked bodies to exceed wall-clock budgets indefinitely. Unwrapping nested `RawIOBase` / socket wrappers that share a raw descriptor causes double-close or premature socket closure when the inner wrapper is garbage-collected.
- **Invariant:** Enforce a single `time.monotonic()` end-to-end deadline across connect, header reads, chunk-size lines, and body reads inside the socket/stream wrapper. When unwrapping a nested deadline wrapper, merge buffered prefix bytes and atomically transfer ownership (`inner._owns_raw = False; inner._raw = None`) so `close()` and garbage collection never close the live stream.
- **Negative controls:** Trickle response headers and chunked bytes slower than the total deadline and assert exact deadline abort; unwrap an inner wrapper, force garbage collection, and assert the outer socket remains open and readable.

## 7. Reasoning-model bounds, FFmpeg thread caps, media sync, and 7-column mobile grids

- **Reasoning-model wrappers:** Reasoning models consume hidden thinking tokens before emitting visible output; a small `max_tokens` (such as `128`) can return HTTP `200` with empty text and `finish_reason="length"`. Enforce `max_tokens >= 2048` (rejecting `0`, negatives, booleans, and strings), fail closed on `finish_reason == "length"` or empty content, parse strict whole-stdout JSON envelopes (rejecting mixed stdout noise), avoid conflicting read-only/plan CLI flags during direct-JSON calls, and persist circuit-breaker state with file locking (`fcntl.flock`), `O_NOFOLLOW`, and atomic `0600` temp-file swaps.
- **FFmpeg concurrency:** Uncapped decoders and filter graphs saturate every CPU core during concurrent jobs. Pass global `-filter_threads N` and `-filter_complex_threads N` once before inputs, place `-threads N` before **every** `-i` input AND before **every** `-c:v` encoder, and fail closed to a small default (such as `2`) when the config value is unset or invalid.
- **Media and test-side-effect guards:** Refuse degenerate repeated phrases before TTS synthesis, cap WebVTT cue durations at `<= 10s`, verify A/V duration alignment (`<= 50ms`) via `ffprobe`, and listen directly to rendered audio (volume detection alone misses non-silent TTS gibberish collapse). Gate default log writers and notification hooks on the test runner environment (such as `PYTEST_CURRENT_TEST`) so automated tests never touch production logs or alert channels.
- **Mobile 7-column CSS grids:** On narrow (`390px`) viewports, intrinsic padding and 3-letter weekday headers blow out equal `1fr` calendar tracks. Apply `min-w-0 w-full` to cells, placeholders, and weekday headers, use 2-letter mobile weekday labels (`Su Mo Tu We Th Fr Sa` below `sm`), and assert zero horizontal overlaps, header-column alignment within `<= 2px`, and zero horizontal overflow at `390x844` and `1440x900`.

## Never

- Never use a permanent `WeakSet` for recursive tree sanitization without unwinding active ancestors in `finally`.
- Never decode PNG chunk types with `.toString("ascii")`, accept ZIP central-directory gap bytes, or pass webpage `textContent` to `innerHTML`.
- Never rely on `Content-Length` alone for body caps or call `json.loads` on untrusted payloads without an `O(n)` nesting-depth check and non-finite constant rejection.
- Never restore refunded pack credits on an in-flight failure without epoch-fenced shortfall absorption.
- Never unwrap a nested socket/stream deadline wrapper without transferring raw descriptor ownership.
- Never run FFmpeg in concurrent workloads without `-threads` before every `-i` and `-c:v`, or call reasoning models with `max_tokens < 2048` without failing closed on `finish_reason="length"`.

## When to use

- Hardening or security-reviewing parsers (JSON, ZIP, PNG, URL, DOM), authenticated APIs, or prepaid billing/webhook logic.
- Debugging hung HTTP clients, FFmpeg CPU starvation, empty `200 OK` responses from reasoning models, or broken mobile calendar grids.
- Writing negative-control regression tests for a PR before merge.

## How to use

1. Copy the `adversarial-parser-and-runtime-invariants` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `adversarial-parser-and-runtime-invariants` skill by name.
3. Example prompts:
   - "Use adversarial-parser-and-runtime-invariants to audit our file upload ZIP/PNG validators and add failing negative controls for gap bytes, bit-7 chunk types, and streaming 413 limits."
   - "Use adversarial-parser-and-runtime-invariants to review our prepaid credit rollback handler, HTTP deadline wrapper, and reasoning-model client."
