---
name: privacy-policy-recipient-audit
description: Compare every codebase covered by a privacy policy at its live commit plus a headless-browser network pass against the visible policy text, triage mismatches into real, harmless, or switched-off calls, audit exact fields and fallback chains, and pin regression tests with stale-explanation detection.
---

# Privacy policy recipient audit

A privacy policy rots quietly: someone adds a price lookup, a fallback AI model, a geocoder, or a third-party script host, every test stays green, and the policy keeps listing last year's vendors. This method compares all codebases covered by a policy at their live deployed commits, checks what a real visitor's browser actually requests, audits what data is sent on each path, and locks the verified list into a regression test.

This is a technical truthfulness check, not legal advice. It answers one question: do the third-party recipients named in the policy match what the live product actually contacts?

## 1. Scan every codebase under the policy at its live commit

One privacy policy often covers a mobile app, a backend API, and a marketing or web app together. Scanning only the server makes mobile-only map or auth frameworks look invented; scanning only the app makes backend email or AI providers look missing.

1. **Pin every repo to its live deployed commit**, not `main` (read from `/health`, deployment metadata, or store release records). Read blobs directly from git (`git ls-tree -r -l --full-tree <ref>` + `git cat-file --batch` with `GIT_NO_LAZY_FETCH=1`) so a dirty working tree never skews the result and nothing is checked out or modified.
2. **Include all relevant roots and skip non-runtime noise.** Include static asset folders (`public/`) alongside source code, and exclude tests, fixtures, mocks, docs, lockfiles, and build outputs. **Exclude the policy pages themselves** from the code evidence scan so a policy can never serve as evidence for itself.
3. **Fail loudly on unreadable coverage.** Report any partial-clone missing blobs or files above your size limit (for example `8 MB`) as `NOT READ` and exit non-zero rather than treating unread files as clean.
4. **Match both hostnames and SDK imports.** Check outbound URL/WebSocket hosts (ignoring your own domains and standard schema/spec hosts) AND library/framework imports that hide endpoints behind SDKs (AI SDKs, payment SDKs, platform map/geocoding frameworks, native sign-in frameworks).
5. **Extract only visible policy text.** Fetch or read the policy and strip HTML comments, `<script>`, and `<style>` blocks first, strip email addresses, and strip tags before matching vendor names. Never let an HTML comment or a `<link href="https://fonts.googleapis.com/...">` tag count as "naming" a vendor to a reader. Reject extracted text shorter than `400` characters (usually a client-rendered SPA page — save the rendered visible text and pass that file instead). If reading a policy embedded in app source (`.swift`, `.tsx`), strip code comments and disabled branches first or verify the rendered sentences directly.

## 2. Ask a real headless browser what loads on page open

Static code shows what *could* be called; a real browser shows what *is* called when a visitor opens a page, and every contacted third-party host receives the visitor's IP address.

1. Open your key public routes in a fresh headless browser context, scroll down the page to trigger lazy loads, and wait briefly for post-load requests. Do not click buttons, submit forms, or sign in.
2. Record three separate sets (excluding your own domains):
   - **Loaded hosts:** every third-party HTTP/HTTPS request and WebSocket connection that actually fired.
   - **Connection hints:** `<link rel="preconnect">` and `<link rel="dns-prefetch">` targets.
   - **CSP-refused hosts:** requests blocked by the page's own `Content-Security-Policy` (via `requestfailed` / `securitypolicyviolation`). Remove these from the loaded set — a CSP-blocked request never leaves the browser, so it is not a data recipient, **but** list it separately because it often indicates a broken feature.
3. Remember the passive limit: anything loaded only after a user tap (camera model, video call, checkout modal) stays in the static code list.
4. Keep a self-test for your browser probe proving that HTML comments and `<link>` tags do not count as naming a vendor, third-party scripts and `preconnect` hints are detected, CSP-blocked scripts are separated from loaded hosts, and dead pages fail loudly.

## 3. Triage the four diff lists as questions, never automatic findings

Compare the code and browser sets against the policy text to produce four lists:

| List | Question to investigate |
| --- | --- |
| Asked, not named | What data is sent there, and does a visitor's action trigger it? |
| Named, not asked | Was the vendor removed, or did the scanner miss an unknown SDK/import? |
| Other non-matched hosts | Usually plain outbound links, but inspect every host on call-like lines (`fetch`, `src=`, `endpoint`, `client`) — form handlers and CDN script hosts often hide here |
| Hostnames in the policy absent from all source files | Likely a swapped or retired server; the policy may be sending readers to the wrong company |

Classify every hit by reading the actual call site:

- **Real:** visitor input or metadata reaches an unnamed outside company (for example, sending a search query and ZIP code to a third-party search API).
- **Harmless (internal only):** a server-side cron or maintainer tool calls the service with zero visitor data.
- **Switched off:** code exists on disk, but the feature is inactive in production (no analytics measurement ID in the live HTML/JS bundle, dependency commented out of requirements, or disabled by a build flag). If an environment variable or secret you cannot inspect controls whether a provider is active, treat it as an open item: draft `"can go to"` wording and state in the handoff what could not be verified.

## 4. Audit what is sent, not only to whom

The vendor list can be 100% right while the policy sentences are still wrong. For each confirmed recipient, read the call site and record the exact fields, trigger, permission, and whether guest users are included:

- **Rounded vs exact data:** check whether coordinates, IPs, or timestamps are rounded or stripped before leaving your server so the policy neither understates nor overstates sharing.
- **Fallback chain order:** `"AI providers such as X"` misleads visitors when `X` is fifth in a fallback chain and four unnamed providers handle normal traffic. List every active provider in the chain.
- **Two operators behind one label:** verify each URL separately; one "maps" bullet can hide two separate companies.
- **Infrastructure hidden in config:** hosting, databases, queues, and object storage often appear only in deployment or IaC config rather than app code.
- **Visitor IP exposure:** third-party fonts, scripts, stock images, and embedded players reveal the visitor's IP address, as do server-side IP-geolocation lookups.
- **Eager load vs user action:** check lifecycle hooks (`useEffect`, `.task`, `onAppear`) that fire on page/screen open rather than waiting for a button tap.
- **Pseudo-local APIs:** platform geocoders and browser speech-recognition APIs often look local in code while transmitting data over the network.
- **Notification sinks and OAuth:** team alerts or support forwards sent to a mail/chat provider disclose those payloads to that provider; third-party sign-in discloses the sign-in event back to the identity provider.
- **Environment-redirectable endpoints:** if a base URL comes from an environment variable, record both the variable name and the checked-in default.

## 5. Reconcile multiple policies for one product

Apps often bundle an in-app privacy view, a website `/privacy` page, and a platform privacy manifest. Diff them against each other first — discrepancies frequently reveal that one copy was updated for a recent release while the others drifted.

## 6. Draft precise wording and lock in a regression test

1. **Write concrete disclosures:** state the company, exact fields sent, when they are sent, and what is *not* sent (for example: `"For local price lookups, <Provider> receives the item name and ZIP code, not your precise location."`). Use `"can go to"` with the full list for fallback chains; avoid `"such as"` or `"listed above"` unless the list is complete. Link to the vendor's own terms for retention and training rules rather than promising terms you did not verify.
2. **Offer data minimization alongside copy edits:** sometimes self-hosting fonts, dropping an unused script, or trimming a fallback chain is cleaner than adding another vendor to the policy.
3. **Require human approval** before publishing any updated policy text; hand over a side-by-side old-vs-new diff.
4. **Follow a three-stage review order:** run the automated code + browser check first, then have a fresh-context agent inspect the code under the instruction *"assume the policy text is wrong"*, and finally have an outside reader inspect only the public policy page for clarity.
5. **Pin the verified list in tests:** add a site test asserting each active recipient appears alongside its data description and retired server names do not appear, and confirm the test fails against the old policy text. Record verified harmless/switched-off hits via an explicit allowlist (`--explained "Vendor=reason"`) that exits non-zero if an explained vendor disappears from code or gets added to the policy, so stale explanations never rot silently.

## Never

- Never declare a policy "complete" solely because a scanner exits `0` — a scanner only knows its vendor list and URL patterns.
- Never add a vendor to a privacy policy merely because its name appears in the repo without checking whether live code sends visitor data to it.
- Never remove a vendor from a privacy policy solely because a static script did not spot it.
- Never print live secrets, API keys, or real visitor data encountered during the audit.

## When to use

- Before an app store submission, product launch, or major release.
- After adding or swapping an AI model provider, search API, map/geocoding service, email/SMS provider, analytics tag, or third-party CDN asset.
- Whenever someone asks "is our privacy policy still accurate?" or a policy uses vague phrases like `"such as"` or `"listed above"`.

## How to use

1. Copy the `privacy-policy-recipient-audit` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `privacy-policy-recipient-audit` skill by name.
3. Example prompts:
   - "Use the privacy-policy-recipient-audit skill to compare our mobile app, backend API, and website at their live commits against our `/privacy` page, run a headless-browser host check, and draft side-by-side updates for any gaps."
   - "Use privacy-policy-recipient-audit to inspect our AI fallback chain and third-party page scripts, reconcile our in-app and web privacy pages, and write a regression test that fails on the current text."
