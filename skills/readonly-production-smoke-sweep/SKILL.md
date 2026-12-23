---
name: readonly-production-smoke-sweep
description: Probe your live sites and APIs with read-only requests, compare each with its last passing baseline, rule out blips and local network faults, and send every failure to a named owner.
---

# Read-only production smoke sweep

A single health endpoint can return 200 while a key page shows an error, an old build is still being served or the certificate is days from expiry. This sweep checks each of those on a schedule or after a deploy, and changes nothing.

Probe only services you own or are authorised to test.

## Method

1. **Write the product list first.** For each product record: owner, base URL, health endpoint, two to five key pages, one safe read-only user path (a search or a public lookup), where the expected version comes from, and a latency budget.
2. **Load the last passing baseline** for each product: status codes, titles, version and typical latency.
3. **Probe each product** with GET or HEAD only, using a User-Agent that identifies the probe:
   - DNS resolves and the TLS certificate is valid for more than 7 more days.
   - The health endpoint returns the expected status and body.
   - Each key page returns the expected status, has its title and meta description, and shows no error text.
   - The read-only user path returns the expected kind of result.
   - The reported build or version matches the expected one.
   - Total time is within the budget.

   ```bash
   curl -sS --max-time 15 -o /dev/null -A 'smoke-sweep' -w '%{http_code} %{time_total}\n' https://<host>/health
   openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
     | openssl x509 -noout -checkend 604800
   ```

   The second command exits non-zero if the certificate expires within 7 days or could not be read. The `curl` line records status and time only, so fetch the body separately for content checks.
4. **Compare each result with the baseline** and note every difference, or "no baseline yet" on a first run. Then classify each product:

   | Result | Meaning |
   |---|---|
   | PASS | every check met |
   | DEGRADED | works, but slow or missing page metadata |
   | FAIL | unreachable, unexpected status, error text on a page, wrong health body or user-path result, wrong version, or certificate within 7 days of expiry |
   | RECOVERED | failed last run and passes now |

5. **Re-probe before reporting a FAIL.** Wait 60 to 120 seconds and try once more.
6. **Suspect yourself when many fail at once.** If more than half the products fail together, request a known-good outside URL before reporting any outage.
7. **Route each non-pass** to the product's owner in one line: product, check, status code, timing, a short redacted error excerpt and where the full results are. Report a recovery in one line too. A failure that repeats for three runs is escalated once, not on every run.
8. **Save a dated result file.** Update a product's baseline only when that product fully passes.

## Checks on the sweep itself

- Every listed product has a row in every run. A missing row is a probe failure, not a pass.
- A step that needs credentials, a write or a paid call is marked "not probed", with the reason.
- Some GET links change state (sign out, unsubscribe, confirm, delete). Leave them out of the path list.

## Safety

- No form submissions, real logins, purchases, deploys, restarts or configuration edits.
- Never log API keys, cookies or tokens. Strip token-like query strings from logged URLs.
- The sweep reports. Fixes happen separately, after the owner agrees.

## When to use

- After a deploy, to check that production still works end to end.
- As a scheduled check across several small products.
- When someone asks "is everything up?" and a ping is not enough.

## How to use

1. Copy the `readonly-production-smoke-sweep` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the readonly-production-smoke-sweep skill on the products listed in products.md and save today's results."
   - "Use readonly-production-smoke-sweep to check the site I just deployed against the last passing baseline."
