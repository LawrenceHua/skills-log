---
name: freelance-opportunity-triage
description: Screen freelance jobs and paid studies against written disqualifiers, draft only claims backed by a verified profile file, and route every spend, signup and human-only step to the owner.
---

# Freelance opportunity triage

An agent can scan and draft far faster than a person, which makes it easy to waste bid credits, overstate experience or miss a step only the person can finish.

## 1. Write the inputs first

- **Facts file:** verified experience, skills and public work samples. It is the only source for claims.
- **Limits:** minimum effective rate, minimum payout, excluded industries and conflicts of interest, available hours, camera or call preferences, and a bid-credit budget with a reserve and daily cap.
- **Platform rules:** what each marketplace allows automated tools to do. Use official interfaces. If automation is not allowed, work from material the owner supplies.

## 2. Verify the listing

Open the actual listing. A search result does not prove it is still open. Record posting age, pay, client verification and history, applicant count and bid cost.

## 3. Give one verdict

| Verdict | When |
|---|---|
| `skip` | Fails a limit, requires an identity or qualification the owner lacks, asks to move contact or payment off the platform, or shows weak client signals you chose in advance |
| `fit-check` | Matches real experience. Proceed only if every screening answer is supported by the facts file |
| `maybe` | The topic is unclear. Read further, then decide |
| `owner-action` | A message, offer, contract, call, identity check or third-party signup |
| `owner-spend` | Anything that costs money or credits beyond a standing approval |

Fresh listings with few applicants and direct invitations usually deserve attention before high volume.

## 4. Draft honestly

1. Check the application log first. Never apply twice to one listing.
2. Start with the client's problem.
3. Map every claim to a line in the facts file. Invent no metric, project or years of experience.
4. Write each proposal for its listing.
5. Return unsupported screening questions to the owner as drafts.

## 5. Gate submission

Submit only with the owner's approval, or under a written standing rule that platform terms allow. Immediately before submitting, recheck the live page: still open, pay and bid cost within limits, reserve intact. Stop if asked to buy credits. Record "submitted" only with the confirmation or the application's record.

## 6. Route human-only steps

When a client needs something only the owner can do, create one clear request the same day with the client's deadline. Follow up before it expires. Never promise in the owner's voice that they will do it.

The failure this prevents: agents acknowledge a required step in the message thread, nobody puts it in front of the person, and the contract lapses.

## 7. Report

Log each scan, skip with reason, application, credit spend, offer and payment. Send one periodic summary: submitted, skipped, awaiting the owner, offers, money earned and money due. Review response rates and adjust the filters.

## Never

- Never bypass a bot check, scrape against platform rules or copy session cookies.
- Never accept a contract or pay for anything without authority.
- Never put payment details, identity documents or an employer's confidential work in drafts or logs.

## When to use

- An agent helps you find and apply for gigs or paid research studies.
- Applications use up credits with few replies.
- Offers or required steps are being missed.

## How to use

1. Copy the `freelance-opportunity-triage` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the freelance-opportunity-triage skill on these five listings with my profile file and limits. Give a verdict and reason for each."
   - "Use freelance-opportunity-triage to draft a proposal and flag any claim my facts file does not support."
