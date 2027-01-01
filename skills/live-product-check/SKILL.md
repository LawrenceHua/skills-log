---
name: live-product-check
description: Verify that a deployed product actually performs its core job through public addresses, not just that its front page returns a success status.
---

# Live Product Check

A front page can answer even when the database, key, queue, or job behind it is gone. Ask each product one question that only a working product can answer, then inspect its pages and exit paths as a visitor would.

## When to use

- After a deploy or configuration change, before calling a product live.
- When uptime checks are green but the product feels dead or incomplete.
- When pages, docs, or onboarding may still offer features that are gone or closed.
- Before reporting that a promised journey works for a real visitor.

## How to use

1. **List products and one core question each.** The question must require the thing that actually breaks: the database, key, queue, search index, auth path, or job runner. Prefer the visitor's core action, such as listing items, showing availability, or loading a catalog.
2. **Read the expected healthy value from the live code when possible.** If code is unreachable, compare against the live answer and mark the check as "unchanged", not "correct".
3. **Avoid health endpoints that test only part of the path.** A health check counts only if its code exercises everything the core job needs.
4. **Look for hollow success.** A success response can still be wrong: check for stale flags, unavailable states, empty lists, zero totals, disabled integrations, or fallback pages.
5. **Test public forms safely.** Send an empty payload only after reading the handler to confirm it refuses before storing or sending. Record what remains unproven, such as whether mail is delivered.
6. **Walk pages as a visitor.** Open the key pages at a mobile viewport, follow primary links, and inspect form and contact destinations. Note any page that offers a feature the backend no longer supports.
7. **Keep cadence proportionate.** A frequent poll can consume a free quota or call a paid model. Use a few checks per day and never poll an address that sends messages or invokes expensive work.
8. **Give one of three verdicts per question:** does its job, broken, or cannot tell from outside. For "cannot tell", name the missing link and request one authenticated read by someone with access.
9. **Track state changes.** Remember since when an item has been broken so repeated runs report newly broken or working again instead of old news.

## Never

- Never guess a hostname or deployment address; take it from the product, deployment, or live code.
- Never claim a form or message journey works just because the page loads.
- Never call an empty-form refusal proof that delivery succeeds.
- Never use a high-frequency poll against a quota-limited or side-effecting endpoint.
