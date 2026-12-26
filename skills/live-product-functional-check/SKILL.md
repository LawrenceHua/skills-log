---
name: live-product-functional-check
description: Prove from the outside that a live product actually does its job, not only that its front page or health endpoint returns 200, using code-backed functional checks, safe empty-form probes, mobile page walks, link and source checks, and runtime error logs.
---

# Live product functional check

A front page can return 200 after the database behind it is gone, and a health endpoint can report `ok` while checking only one of the dependencies the product needs. This method asks each live product one falsifiable question that only a working product can answer, inspects its pages as a visitor on a phone would, verifies which commit is actually deployed, and reads the product's own runtime error log even when every uptime monitor is green.

Check only products you own or are authorized to test.

## 1. Confirm which host and commit are live first

Before investigating or fixing anything, confirm which host answers for the domain and which commit is deployed there. A bug seen on one host can belong to an old copy while visitors use another.

```bash
curl -sI https://<host>/ | grep -i '^server:'
```

Read the live commit SHA from the product's version or health endpoint, or from your hosting platform's deployment metadata. Compare it against your release branch to see whether live is ahead, behind, or from another branch. If a manual deploy carries no commit metadata, record the version as `unknown` rather than guessing `main`.

## 2. Write one falsifiable functional question per product

Maintain a small structured check list (for example `products.json`) where each entry asks a question that requires the thing that actually breaks: the database, the third-party API key, or the queue. The best question is what a visitor came for — the list of items, available booking slots, or current catalog — read from a public endpoint.

```json
{
  "checks": [
    {
      "product": "Shop",
      "question": "Are live items returned from the database?",
      "url": "https://example.com/api/items?limit=1",
      "expect": [
        {"json": "items", "filled": true},
        {"json": "stale", "is_not": true}
      ],
      "note": "Shown when this check fails"
    }
  ]
}
```

Apply these rules when writing each check:

- **Read the healthy value from the live commit's code**, or from the release branch if live commit metadata is missing, and record which you checked. Do not guess `"up"` when the code returns `"ok"`. If the source code is unreachable, record the current live value and state in `note` that the check proves only "unchanged", not "right".
- **Verify what a health endpoint actually tests.** A health route counts only if its handler exercises every dependency the job needs. An endpoint that checks only whether environment variables are set, or tests one API while skipping the database, does not prove the job works.
- **Reject rules a parked page would pass.** A 200 status alone is never enough. Check for non-empty arrays, expected content types, or absence of markers like `stale`, `unavailable`, or `total: 0`.
- **Follow where the page sends visitors.** Extract links and forms from the rendered page (`sms:`, `tel:`, `mailto:`, `<form>`). A `mailto:` link routes to a person and cannot be verified from outside; record it as such.
- **Never guess hostnames.** Take every URL from the live page, source code, or deployment record — never from `<project>.<platform-domain>`, which may belong to someone else.
- **Mind request volume and cost.** Polling every 5 minutes is 288 calls a day and can exhaust a free tier. Run functional checks a few times a day, and never point them at endpoints that invoke paid AI models or send messages.

Persist the previous run's status beside the list so repeated runs distinguish `NEWLY BROKEN` and `WORKS AGAIN` from ongoing failures.

### Code-gated empty-form probe

To check that a form endpoint is alive without creating records or sending mail:

1. **Read the form handler's code first** at the live commit. Confirm that an empty JSON body (`{}`) is rejected with `400` or `422` *before* anything is stored, queued, or emailed.
2. If you cannot read the handler code, or if empty fields are not rejected up front, **do not probe it**; record `form not tested`.
3. When safe, send one empty `POST {}` expecting `400` or `422` plus an expected validation message.
4. State plainly in `note` what remains unproven (for example: "proves the form handler responds, not that mail is delivered").

If you already know a product is broken from code or logs, record a `known_fault` entry so the report stays `BROKEN` even while the page answers 200, until the fault is fixed and removed.

## 3. Walk the pages at phone width and check every way out

1. **Passive mobile page walk:** Open pages one at a time in a headless browser at a phone viewport (`390px` wide) up to an explicit page cap (for larger sites, slice URLs from `sitemap.xml` in batches). Record console and script errors, failed network requests, broken images, horizontal overflow, nearly empty pages, and dead links (including file links). Never click buttons, submit forms, or follow query-string action URLs. Mark pages past the cap as `NOT opened`.
2. **Check outbound offers and hidden links:** A 200 status does not prove an offer is still open — closed betas, retired demos, and hosting notices often return 200 with a closed banner. Check outbound links not only on pages, but also inside chatbot prompts, project data JSON, mail templates, and READMEs. Flag redirects to unexpected domains (`look`) and hosts that block automated clients (`refused`) for a quick manual open.
3. **Scan raw page source for leaks:** Inspect live HTML and inline comments for exposed phone numbers, email addresses, key-shaped strings, and public source maps, masking any hit in your report. Treat an unreadable page as `NOT READ`, never as clean.

## 4. Read runtime error logs even when monitors are green

Pull grouped runtime errors from your hosting or logging platform over the last several days (grouped errors retain first-seen dates even when raw line logs expire after a day).

- Prioritize paths with a human waiting behind them: contact forms, checkout, auth, booking, `failed`, `refused`. Collapse repeated quota errors into one root cause.
- Check for **silent failures that log nothing**: read what a form handler does *after* saving a submission. Look for submissions stored with no notification path, or auxiliary calls (analytics counters, CRM writes) without timeouts that block mail delivery until the request times out.
- Never copy visitor names, emails, or message bodies from logs into reports; summarize only counts and dates (for example: "1 failed submission, first seen Dec 19").

## 5. Verdict and failure handling

Assign each product one of three verdicts:

| Verdict | When |
| --- | --- |
| `does its job` | The functional question covers what visitors come for and returns the code-verified healthy result |
| `broken` | The check fails twice, at least one minute apart, or a confirmed `known_fault` / runtime error blocks the core job |
| `cannot tell from outside` | The core action requires messaging, calling, signing in, or private credentials; check the nearest public endpoint sharing that dependency, name the unproven gap, and note that an authenticated check is needed |

When something is broken:

1. **Re-check after one minute** (and more than once during an outage, since brief caches or circuit breakers can mask a failing database). Find the cause in the runtime log before naming it.
2. **State what a visitor cannot do**, promise by promise from the front page, and what the UI tells them instead (such as showing "Sent!" while delivery failed). Report `first seen on <date>` rather than claiming when the outage began if logs have a retention window.
3. **Put what must not be lost first.** When repairing a form or handler, ensure the primary action is not blocked behind slow optional writes without timeouts; test it against a dependency that hangs.
4. **Add the failing question to the check list** so the repair proves itself as `WORKS AGAIN`.

## Never

- Never report a product as working solely because its homepage opens or a health route returns `ok`.
- Never guess an expected healthy value, and never loosen a check rule to make a red row turn green.
- Never report a `404` on a code-host link as a missing page without checking whether it is a private repository.
- Never test live forms with a real customer's contact details or submit fake names and addresses to a live endpoint.

## When to use

- After a deploy, or before calling a product live.
- When uptime monitors are all green but users or owners suspect a product is broken.
- When auditing a portfolio of sites, forms, chatbots, or docs for dead links, closed betas, or silent delivery failures.

## How to use

1. Copy the `live-product-functional-check` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the live-product-functional-check skill to write falsifiable checks for our live endpoints, verify which commit is deployed, and check runtime errors."
   - "Use live-product-functional-check to inspect our public pages at 390px, check links in our README and chatbot prompts, and report what cannot be proven from outside."
