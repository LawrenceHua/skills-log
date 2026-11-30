---
name: assisted-login-handoff
description: Handle a sign-in an agent needs by checking existing sessions read-only, handing any login, CAPTCHA or MFA step to the account owner in a visible browser, then verifying and recording only non-secret metadata.
---

# Assisted login handoff

An agent often needs a signed-in service. It should not type passwords it has seen, get around a bot check or keep copies of session data. This flow lets the agent do the checking and leaves authentication to the person who owns the account.

## Rules that apply at every stage

- Never bypass or solve a CAPTCHA, bot challenge or multi-factor prompt. Never ask the owner to paste a password or one-time code into chat.
- Never read, copy or move cookies or session files between browser profiles.
- Never store, print or pass a raw secret. Secrets stay in a password manager, the operating system's credential store or the service's own browser profile.
- Keep an allowlist of services and their exact login hosts. Accept only `https` URLs. Refuse other schemes, URLs with embedded credentials and unlisted hosts. Match the parsed hostname, not a substring.
- Check the host again after redirects. An unlisted identity provider is a stop, not a new entry.
- Keep accounts that belong to a different trust boundary (for example an employer's) out of this flow.
- If a check cannot be completed, refuse.

## Stage 0: read the current state

Open no browser. Use presence-only and status checks, such as a command-line tool's "who am I" command or a recent success receipt. Do not print token values.

Report each service as `signed_in`, `signed_out`, `expired` or `unknown`, with the check used and its time. A stored credential proves only that it exists, not that it works. A file that says "logged in" last week is history, not current state.

If the needed account is verified signed in with the expected identity, go to Stage 2.

## Stage 1: hand off to the owner

1. Preview first: service, exact URL, browser profile and what the owner will be asked to do.
2. Open the allowlisted URL in a visible browser, using a separate profile for that service that only the local user can read.
3. Create one request for the owner, and tell them through a channel they read. Include the service, the reason, the machine and the time limit. Do not create a second request while one is open.
4. Wait for a set time. Check sign-in state read-only. Do not click, type or reload the owner's authentication page.
5. On timeout, report `awaiting_owner_login` with its own exit code and stop. Do not retry in a loop.

A login form, bot challenge, MFA prompt, password reset or consent screen all mean hand off. Granting consent, creating credentials and changing account settings are the owner's actions.

## Stage 2: verify and record

Confirm the sign-in with a check that needs authentication, and confirm it is the expected account. A page that loaded is not proof.

Then record metadata only:

| Field | Example |
|---|---|
| service | `example-host` |
| status | `verified_signed_in` |
| verified_at | UTC time |
| auth_method | browser session, OAuth, CLI login |
| profile | a logical profile name |
| secret_ref | a pointer to a vault item, never its value |

Store the record readable only by its owner, append each action to an audit log and close the open request.

If the owner completes setup elsewhere, let them register the pointer. Mark it unverified until a live check passes.

## Test it

With fake services and a temporary state directory, show that the flow refuses a non-https URL, a look-alike host, embedded credentials, a redirect to an unlisted host and a forbidden profile. Show that a challenge page causes a handoff, a timeout stops cleanly and no secret-shaped string reaches state or logs.

## When to use

- A connector, dashboard or command-line tool needs sign-in or renewal.
- Browser automation hits a CAPTCHA or MFA prompt.

## How to use

1. Copy the `assisted-login-handoff` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the assisted-login-handoff skill to check which of my deploy tools are still signed in. Do not open a browser yet."
   - "Use assisted-login-handoff to get this dashboard signed in. Hand any challenge to me and tell me exactly what to do."
