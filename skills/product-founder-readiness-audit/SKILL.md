---
name: product-founder-readiness-audit
description: Run a read-only, SSRF-safe public audit of a product umbrella across live pages, API health, and store/catalog probes scored on a 100-point rubric covering infrastructure trust, homepage founder attribution, and verifiable proof signals, backed by negative controls.
---

# Product and founder readiness audit

A product can be live and technically working while still failing a first-time investor, partner, or buyer in the first ten seconds: the founder's name is buried on `/about` with zero mention on `/`, security headers went missing in a redeploy, the homepage links to a stale demo, or the public API and store listing disagree with the landing page copy. This method audits one product umbrella at a time through two paired lenses — live infrastructure trust and public founder/product conviction — using read-only SSRF-safe probes and a deterministic 100-point scorecard.

Run this audit only against public websites, APIs, and store listings you own or are authorized to assess.

## 1. Define one manifest per product umbrella

Keep a small declarative config per product so repeated runs measure the exact same surface:

```json
{
  "product": "<product-slug>",
  "display_name": "<Product Name>",
  "primary_url": "https://<primary-domain>",
  "pages": [
    {"id": "home", "url": "https://<primary-domain>", "required": true},
    {"id": "about", "url": "https://<primary-domain>/about", "required": true},
    {"id": "privacy", "url": "https://<primary-domain>/privacy", "required": false}
  ],
  "api_probes": [
    {"id": "prod-health", "url": "https://api.<primary-domain>/health"},
    {"id": "store-lookup", "url": "https://itunes.apple.com/lookup?id=<app-id>"}
  ],
  "founder_keywords": ["<founder name>", "founder", "ceo"],
  "proof_keywords": ["<verified domain metric>", "<live beta or launch proof>", "<platform keyword>"]
}
```

Reject unknown product slugs or invalid output identifiers fail-closed (for example, restrict target IDs to `[a-z0-9][a-z0-9_-]{0,63}` and enforce output-directory containment).

## 2. Fetch strictly read-only with SSRF and header hygiene

1. **Allow only `http` and `https`** and send `GET` requests with a strict timeout and response byte cap. Never submit forms, mutate accounts, or modify external profiles.
2. **Block private networks on every hop:** resolve hostnames before connecting and refuse loopback, private (`RFC 1918`), link-local, carrier-grade NAT (`100.64.0.0/10`), multicast, and reserved IP ranges. Re-validate on every HTTP redirect and strip any auth or cookie headers across redirects.
3. **Persist only allowlisted public headers:** record only non-sensitive security headers (`strict-transport-security`, `content-security-policy`, `x-frame-options`, `x-content-type-options`, `referrer-policy`, `server`, `cache-control`). Never persist `Set-Cookie`, tokens, or arbitrary raw header dumps.
4. **Scrub every output before writing:** run every generated report string (including error messages and snippets) through a secret/credential redactor and write artifacts atomically (`0700` directory, `0600` files, refusing symlinks).

## 3. Score the 100-point paired rubric

Evaluate the fetched HTML (decoded visible text, not raw markup) and probe responses across three weighted axes:

| Axis | Max points | What moves the score |
| --- | ---: | --- |
| **Product & Infrastructure Trust** | 40 | Public DNS resolves, HTTP `200` on all required routes, enforced HSTS and CSP/framing headers, live API `/health` parity, and matching app-store or catalog lookup status |
| **Founder / Leadership Portrayal** | 35 | Founder explicitly credited on the **homepage** `/` (never hidden only on `/about`), clear role title (`Founder` / `CEO` / `Creator`), and working cross-links to verifiable public profiles (such as GitHub and LinkedIn) |
| **Investor & Partner Conviction** | 25 | Verifiable proof signals on primary pages (concrete domain credibility, honest beta/launch status, real live counts or external benchmarks) plus a clear, reachable primary call-to-action |

### Flag hidden-attribution gaps explicitly

Do not average away a homepage gap using `/about`. If the founder is named on `/about` while the homepage `/` has `0` founder mentions or missing profile cross-links, deduct points on the Founder axis and raise a top-ranked copy fix naming the exact page and missing element.

## 4. Emit ranked fixes and structured scorecards

Write three synchronized artifacts per audit run:

1. **Timestamped + `latest` Markdown report:** total score, per-axis breakdown, exact probe statuses (marking unreachable pages as `UNREACHABLE`, never clean), and a ranked `P0`/`P1`/`P2` fix list with exact page URLs and copy/header changes.
2. **Machine-readable JSON scorecard:** structured axis scores, probe timings, allowlisted headers, and missing-keyword lists for diffing across releases.
3. **Optional declarative UI scorecard:** if surfacing the result in a dashboard or approval card, emit only safe declarative primitives (`card`, `column`, `row`, `text`, `list`, `divider`, `button`) with zero raw HTML tags or `file:` URLs.

## 5. Prove the auditor with negative controls before trusting scores

Before trusting an A-tier score, run a self-test proving all five controls pass:

| Control | Required outcome |
| --- | --- |
| `neg_invisible_founder` | Page naming the founder only on `/about` (0 mentions on `/`) scores low on Founder Portrayal and flags the homepage gap |
| `neg_secrets_scrubbed` | Planted key-shaped token in a response body or error string is masked before any Markdown/JSON output is written |
| `neg_invalid_target_refused` | Unknown product slug, path traversal, or private/loopback URL is refused fail-closed |
| `pos_strong_umbrella` | Healthy HTTPS site with HSTS/CSP, homepage founder attribution, cross-links, and proof signals scores A-tier |
| `schema_valid` | Emitted JSON and declarative UI card validate strictly with zero raw HTML or `file:` links |

## Never

- Never mutate live sites, DNS, app store listings, or public profiles from the auditor — read-only `GET` probes only.
- Never lower scoring thresholds or fabricate founder mentions when attribution is missing from `/`.
- Never allow raw cookies, API keys, or private internal identifiers into saved audit artifacts.
- Never skip the negative-control self-test after changing scoring rules or regexes.

## When to use

- Before a product launch, fundraising round, partnership outreach, or press/directory submission.
- When auditing a portfolio of personal or startup product sites to ensure each umbrella credibly links the product, live APIs, and founder.
- After redesigning a homepage or migrating domains, to confirm security headers and founder attribution did not quietly regress.

## How to use

1. Copy the `product-founder-readiness-audit` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `product-founder-readiness-audit` skill by name.
3. Example prompts:
   - "Use the product-founder-readiness-audit skill to audit `https://example.com` and `https://api.example.com/health` read-only, score all three axes out of 100, and rank the highest-impact homepage fixes."
   - "Use product-founder-readiness-audit to write a repeatable audit script with the five positive and negative controls so we can run it before every launch."
