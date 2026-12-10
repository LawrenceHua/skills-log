---
name: public-footprint-exposure-audit
description: Audit your own live sites, APIs and public code-host pages read-only for DNS, TLS and header gaps, leftover template text and leaked secrets, reporting every finding in masked form.
---

# Public footprint exposure audit

Things you already published drift: a certificate nears expiry, a security header disappears in a redeploy, a repository still links to a template demo, a token sits in a README. This audit looks at what a stranger can see, and changes nothing.

Run it only against sites and accounts you own or are authorized to assess.

## 1. List the surfaces

Write the list down in a file so each run covers the same ground:

- websites and their important subpages;
- public API health endpoints;
- your public code-host profile and public repositories;
- public profile pages that link back to your products.

Mark each one critical or secondary.

## 2. Fetch safely

A scanner that follows any link can be steered into your own network.

- Allow only `http` and `https`, and refuse URLs that carry a username or password.
- Resolve the host and refuse loopback, private, link-local, carrier-grade NAT, multicast and reserved addresses.
- Repeat both checks on every redirect, and drop authorization and cookie headers when following one.
- Send read requests only, with a timeout and a cap on how much of the body you read.

## 3. Check each web surface

| Check | Finding |
|---|---|
| DNS resolves | no addresses, or a non-public address |
| TLS handshake | failure, or fewer than 14 days left on the certificate |
| HTTP status | anything unexpected on a listed route |
| `Strict-Transport-Security`, `X-Content-Type-Options` | missing |
| `Content-Security-Policy` (HTML) | missing, report-only, or allowing `unsafe-eval` |
| Framing protection (HTML) | neither `X-Frame-Options` nor a `frame-ancestors` directive |
| CORS (pages and APIs) | wildcard origin where the response should not be readable by any site |

A wildcard on deliberately public data is often fine, so judge it by what the response contains.

Keep only whether each security header is present. Never save cookie headers or a full header dump.

## 4. Check the code host

- Read profile fields: name, company, website, bio.
- For every public repository, read the description and homepage link.
- For active repositories that are not forks, read the README too.
- Flag template or placeholder homepage links, local addresses, sample names left from a starter kit and links to domains you no longer own.

This covers published metadata and READMEs only. It does not scan source files or git history, so say that in the report and use a dedicated secret scanner for those.

## 5. Scan for exposures, masked from the start

Look for private key blocks, provider API keys and access tokens, bearer and session headers, credentials embedded in URLs, hardcoded password assignments, government ID number patterns, private network addresses and local home-directory paths.

- **Bound the patterns.** Require word boundaries and a realistic minimum length. A short key prefix also occurs inside ordinary hyphenated words.
- **Allow placeholders by exact value only.** Skip a value that is exactly `changeme` or `your-api-key`. Never skip one because it merely contains "example".
- **Mask at detection.** A finding records source, line, rule, severity, a redacted preview and the fix. The raw value is never stored or printed.
- **Scrub again before writing.** Run every string in the report, including error messages, through the same masking.

## 6. Prove the scanner before trusting a clean result

Keep fixtures with fake values and require all of these to pass:

1. Each exposure type is detected.
2. No raw fake value appears anywhere in the output.
3. Look-alike harmless text (an ordinary hyphenated name, a date) is not flagged.
4. A planted placeholder link is flagged.
5. A private-address target and a redirect to one are refused.

Rerun them after any change to the rules.

## 7. Report and act

- Lead with exposed credentials. **Rotate or revoke first, then remove the text and clean history.** Removing it does not make a copied key safe.
- Then broken DNS, TLS or critical routes, then header gaps, then stale links and placeholders.
- State which surfaces were reached and which could not be checked. An unreachable page is not a clean page.
- Draft any profile or copy changes for the owner. Do not edit accounts, DNS or deployments from the audit.

## When to use

- Before a launch, a job search, a fundraising round or anything else that sends people to look you up.
- On a schedule, for a person or small team with several sites and public repositories.
- After moving domains or redeploying with new hosting settings.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `public-footprint-exposure-audit` skill by name.

Example prompts:
- "Use public-footprint-exposure-audit on my two sites and my public repositories. Read-only, with every finding masked."
- "Use public-footprint-exposure-audit to build a scanner with fixtures that prove it never prints a raw secret."
