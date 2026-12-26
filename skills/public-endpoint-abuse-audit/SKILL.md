---
name: public-endpoint-abuse-audit
description: Audit the live deployed commit of a web product for public API routes a stranger can abuse to run up AI, media, or messaging bills, send mail or texts in your name, or trigger server-side requests, then confirm safely without spending money and lock in global caps and inventory tests.
---

# Public endpoint abuse audit

Every public endpoint a product exposes should answer three questions: **who pays, who gets mail or texts, and which addresses can the server be made to open.** Any route that triggers a metered API, sends outbound communications, or fetches a caller-influenced URL needs a **global limit across all callers together**. A per-visitor rate limit is not enough (one attacker can rotate addresses), and requiring sign-in is not enough if anyone can self-register an account.

Audit only products you own or are authorized to test.

## 1. Identify the live deployment and commit first

Before reading code, determine where the product runs (deployment manifests, Dockerfiles, workflows) and which commit is currently live (from the health endpoint's version/SHA field or the hosting platform's production deployment list).

- Audit the **live deployed commit**, not `main`. Auditing `main` alone can raise false alarms on unreleased routes or hide a real hole that was patched on `main` but never deployed.
- If nothing is deployed yet, audit the candidate commit and state that plainly.

## 2. Map every public route to sensitive sinks

Walk every exposed route handler (framework API routes, server actions, serverless functions, backend routers, and internal HTTP hops between services in the same repo) and trace function calls to three sink classes:

1. **Metered spend:** LLM/AI APIs, image/video/audio generation, SMS/voice providers, paid search/enrichment/scraping APIs.
2. **Outbound messaging:** Email APIs, SMTP, SMS, push notifications, or webhooks that contact external recipients.
3. **Server-side fetches (SSRF):** HTTP clients or headless browsers that open URLs built from or influenced by caller input.

Even if an automated scan finds zero unguarded routes, inspect two blind spots manually every time:

- **Unmapped sinks:** Files that call paid or messaging SDKs without a traced route (verify whether they are offline scripts/jobs, or server routes missed by the scanner).
- **Unknown hosts and packages:** Third-party APIs or newly added SDKs not in your checklist, plus routes in GraphQL, tRPC, dynamic route loops, gateway middleware, or caller-chosen bucket/file/model/function names.

## 3. Audit each flagged route and each guard

For every route reaching a sink, classify its protection (`NO GUARD`, `per-visitor only`, `open sign-in only`, `hands off to queue/service`, `global guard`, or `disabled upstream`) and verify the actual implementation. First clear real false alarms explicitly (an unmounted router, an unreachable branch, a read-only status call, or a client whose env var name never matches deployment config). Then ask six questions:

1. **Does the guard run *before* the paid or outbound call?** Counting after a response arrives lets a burst of concurrent requests slip through simultaneously.
2. **What does the limit actually identify and where is it stored?**
   - On many hosts, the caller controls the first value of `X-Forwarded-For`; use only the client-IP header overwritten by your reverse proxy or platform.
   - Caller-supplied cookies, device IDs, or session tokens can be rotated freely.
   - An in-memory counter (`Map`, process global) resets on every deploy or cold start and multiplies across serverless instances. Budget caps require a shared durable store (database, Redis, KV) plus a provider-side hard limit.
3. **What is the worst-case daily cost?** Compute `requests/day × paid calls/request × unit price`. Watch for loops over user-supplied arrays and unbounded text fields that multiply per-request cost.
4. **What happens when the counter store is unreachable?** Paid and AI routes must **fail closed** (refuse). A low-risk contact form may fail open only with a strict timeout on the counter lookup so it cannot hang forever.
5. **Is a retired feature only hidden in the UI?** Removing a page or button leaves the underlying API route live unless the route itself is disabled.
6. **Is an internal service reachable from the internet?** If so, audit its routes directly regardless of what the frontend checks.

If a route hands work to a queue or downstream service, ask the same three abuse questions at the receiving end.

## 4. Confirm externally without spending money

To verify whether a flagged route is reachable on the live host **without** triggering a paid call or sending a message:

1. **Read the live route handler first.** Confirm that required body fields are validated and rejected *before* any paid API call, mail send, or fetch executes. If no fields are required, an empty body *is* a paid call — **do not probe it**. Never probe a `GET` endpoint that incurs cost.
2. Send one empty JSON `POST`:

```bash
curl -s -o /dev/null -w '%{http_code}\n' -X POST \
  -H 'content-type: application/json' -d '{}' \
  -A "endpoint-audit/1" https://<host>/<route>
```

Interpret the status code carefully:
- `401` / `403`: requires authentication (still check whether anyone can self-register).
- `400` / `422`: unauthenticated callers reach input validation.
- `404` / `405`: wrong HTTP method or different mounted prefix.
- `503`: disabled or dependency unavailable.

## 5. Repair and prevent regressions

When fixing an exposed endpoint:

- **Add a global daily cap reserved before the call**, backed by a shared store that fails closed when unreachable, controlled by a setting where `0` disables the feature cleanly. Keep a per-visitor limit alongside it so one caller cannot exhaust everyone else's daily pool, and separate guest and signed-in pools.
- **Bound payload size:** Cap array lengths, string lengths, and batch counts; set a monthly hard spend limit in each provider's console as a backstop.
- **Inspect the rate-limited fallback response:** Adding a limit makes fallback paths common. Confirm the fallback copy is safe and accurate, and keep sign-out, cancellation, and critical safety paths ahead of the limiter.
- **Authenticate unattended callers:** Cron jobs and webhooks must verify a shared secret or cryptographic signature and fail closed when unconfigured.
- **Add a paid-routes inventory test:** Maintain a unit test that enumerates every route reaching a paid, messaging, or external-fetch sink and fails CI whenever a new route is added without an explicit guard or documented exemption.

## Never

- Never report a static hit as a live vulnerability before reading the handler on the live deployed commit.
- Never treat an automated scan's exit 0 or a guard's function name as proof — read the guard's actual enforcement and storage once.
- Never send a valid payload, real email address, or real phone number during an external probe.
- Never paste raw guard source code or configuration values into audit reports; cite file paths and line numbers only.
- Never raise or remove a spend cap to make an endpoint "work again" without the owner's explicit approval.

## When to use

- Before launching a new product or exposing any AI, media-generation, SMS, email, or URL-fetching endpoint.
- After an unexpected AI, video, email, or messaging bill.
- When auditing an existing app to see whether strangers can run up costs or abuse outbound messaging.

## How to use

1. Copy the `public-endpoint-abuse-audit` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the public-endpoint-abuse-audit skill on this repository at the live deployed commit and rank every unguarded or per-visitor-only paid endpoint by worst-case daily spend."
   - "Use public-endpoint-abuse-audit to check our API routes for open email/SMS sending and add a unit test that fails if a new paid route ships without a global cap."
