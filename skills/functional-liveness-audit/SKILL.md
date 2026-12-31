---
name: functional-liveness-audit
description: Verify that a live product performs its core job, not just that its front page or health endpoint responds, by asking each product a question only a working product can answer and walking pages as a visitor.
---

# Functional Product Liveness Audit

An uptime monitor can stay green while the database, key, queue, or downstream provider is broken. For each product, define one question that requires the full working path, call a public address, and judge the actual answer. Then walk the product's pages as a visitor would.

## When to use

- After a deploy or before calling a product live.
- When every uptime check is green but users report the product is dead.
- When health endpoints check configuration but not the dependencies the job needs.
- When pages, chatbots, or READMEs may advertise dead links or closed features.

## Process

1. List each product and the visitor's core job. For each, choose the nearest public address that requires the same database, key, or queue: item list, availability, menu, search result, or a health endpoint whose code uses every dependency.
2. Read the healthy value from the live code, not from memory. If code is unreachable, record the live value and note that the check proves unchanged, not correct.
3. Define assertions that a parked page, empty shell, or generic error page cannot pass. Reject rules that a 200 HTML page would satisfy. Check for stale, unavailable, total zero, empty lists, and provider errors inside 200 responses.
4. If testing a form, send an empty payload only after reading the form code to confirm it refuses before storing or sending. Expect a validation status and specific error text. If code is unavailable, write form not tested.
5. Run the checks a few times a day, not every few minutes on free quotas. Never call an address that triggers AI spend or sends a message.
6. Record state transitions: newly broken, still broken, works again. A verdict of broken requires two bad answers a minute apart.
7. Open key pages at mobile and desktop widths. Check navigation, primary actions, links, and forms. Confirm that every visible claim leads somewhere real.
8. Give one of three verdicts per product:
   - does its job: the question covers the core job and the answer is correct.
   - broken: the answer is wrong twice.
   - cannot tell from outside: the core action requires texting, calling, signing in, or sending. Name the nearest public check and the missing authenticated step.
9. Report exact URLs, assertions, timestamps, and residual blind spots.

## Traps

- A health endpoint that checks credentials may not check the database or queue the product also needs.
- A 200 with an ok field does not mean the provider accepts the key.
- A front page can answer while forms time out and messages are never sent.
- Do not guess hostnames; take them from the page, code, deployment, or configuration.
- A monitor that only checks 200 can pass a parked domain or an old copy.
- Public checks alert nobody; state who must be told.

## Verification

- Each product has one question that fails if its core dependency fails.
- Assertions are written from the live code or explicitly marked as unverified.
- The report separates working, broken, and unverifiable from outside.
