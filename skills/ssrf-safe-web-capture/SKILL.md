---
name: ssrf-safe-web-capture
description: Let an agent fetch or screenshot a user-supplied URL without reaching internal networks, using single-resolution IP validation, a pinned-IP proxy, a browser route guard and re-validated redirects.
---

# SSRF-safe web capture

Any agent step that takes a URL and fetches or renders it (screenshots, link previews, icon fetches, scrapers) can be pointed at internal addresses: loopback services, private ranges, cloud metadata endpoints or local files. Check-then-fetch with two separate DNS lookups is not enough, because DNS can change between the check and the use. Use four layers.

## Layer 1: validate the host once, globally

1. Accept only `https` (and `http` if you must). Refuse `file:`, `ftp:`, `data:` and anything else.
2. Refuse empty hostnames and obviously private ones (`localhost`, names ending `.local`, `.internal`, `.lan`).
3. Resolve the hostname **once** and require **every** returned address to be globally routable. Block loopback, RFC 1918 private ranges, link-local (including the cloud metadata address), carrier-grade NAT (100.64.0.0/10), multicast and reserved ranges. Check both IPv4 and IPv6, including IPv4-mapped IPv6 forms.
4. Keep the validated address. All later connections use it, not a fresh lookup.

## Layer 2: pinned-IP validating proxy

Run the headless browser or HTTP client through a small ephemeral local proxy that connects **directly to the validated, pinned IP** for that host (handling plain requests and `CONNECT` tunnels). This removes the DNS-rebinding window and browsers' own secure-DNS lookups from the equation. Bind the proxy to loopback on a random port and tear it down afterwards.

## Layer 3: browser route guard

Install a request interceptor on the browser context that aborts, fail-closed, any sub-request with a disallowed scheme or a host that fails the same validation. Pages load images, frames and scripts from other hosts; each one must pass.

## Layer 4: pinned, bounded fetches for assets

For separate fetches (icons, thumbnails): re-validate **every redirect target** with the Layer 1 rules, refuse redirects to local files or loopback ports, require an `image/*` content type, and cap the read size (for example 2 MB). Set a total timeout.

## Isolation rules

- Launch an ephemeral, sandboxed browser with a throwaway profile. Never attach to your own logged-in browser's debugging port or reuse its profile.
- Never add an "allow local" flag for untrusted input. If you need local capture for your own dev server, keep that as a separate code path with a clearly named flag that refuses to run on untrusted URLs.
- Log the final resolved IP and every blocked request so refusals are explainable.

## Negative controls (prove it fails closed)

Test that each of these is refused: `http://127.0.0.1/`, `http://localhost/`, `http://[::1]/`, the cloud metadata address, `http://10.0.0.1/`, a CGNAT address, `file:///etc/hosts`, a public host that 302-redirects to a private one, and a hostname that resolves to both a public and a private address. Add one positive control: a normal public site captures successfully.

## When to use

- Building a feature where users or other agents supply URLs that your server or agent will open.
- Reviewing an existing screenshot, preview or scraping tool for SSRF.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `ssrf-safe-web-capture` skill by name.

Example prompts:

- "Use ssrf-safe-web-capture to harden our link-preview endpoint, then write the negative-control tests."
- "Review this headless screenshot helper against the four SSRF layers and list what's missing."
