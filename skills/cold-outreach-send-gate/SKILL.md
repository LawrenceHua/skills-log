---
name: cold-outreach-send-gate
description: Check each cold outreach draft and follow-up before it is queued or sent, covering suppression, live links, promised proof pages, length, opt-out, sender identity, send window and human approval.
---

# Cold outreach send gate

Agents can draft outreach faster than anyone can review it, so weak or non-compliant drafts pile up. Put a deterministic pass/fail gate between drafting and sending. A different model writing the drafts should not change the gate.

This is a quality and hygiene checklist, not legal advice. Rules for unsolicited messages differ by country, and some require consent before the first message. Confirm what applies to the sender and recipient.

## 1. Settings the sender decides first

Maximum body length, sender name and signature, postal address, opt-out wording, allowed send hours in the recipient's time zone, the suppression list location and who approves sending.

If a required setting is missing, the gate fails. The agent does not make up an address or choose a compliance risk for the sender.

## 2. Checks

| Check | Fails when |
|---|---|
| Recipient | missing, malformed or not the person the draft addresses |
| Suppression | the address or its domain is listed, or the list cannot be read |
| Offer proof | the message promises a mock-up, audit or before-and-after page that is not live, or does not show what is promised |
| Links | any link fails on the day of sending |
| Length | the body exceeds the limit, for example 300 words |
| Focus | the main link is buried, or the text repeats at length what the page already shows |
| Claims | a statement about the recipient or your results has no source |
| Opt-out | no clear, working way to stop further messages |
| Identity | sender name or signature missing, or headers or subject would mislead |
| Postal address | required for this message and absent |
| Style | breaks the sender's house rules, such as banned phrases or names |
| Send window | outside allowed hours; fail inside quiet hours, warn at the edges |

For commercial email under the US CAN-SPAM Act, the basics include accurate headers, a non-deceptive subject, identification as an advertisement, a valid physical postal address (a registered post office box or private mailbox can qualify) and a working opt-out honoured within 10 business days. It also covers business-to-business email. Check the current official guidance.

A page returning HTTP 200 proves only that something loaded. Check for expected content, and look at it once before the first send.

## 3. Make it executable

- Input is one draft with its recipient. Output is PASS or FAIL plus every failed check, in plain text or JSON.
- Exit 0 means pass and 1 means fail. A crash or unreadable input is also a fail.
- The gate only reads. Fetch only links on an allowlist of your own domains, so a draft cannot point the checker at an internal address. Do not follow redirects off that list. Check other links by hand.
- Do not request one-time or unsubscribe links, because fetching them can trigger an action.
- Keep passing and failing fixture drafts, one for each check.

## 4. Gate the backlog before writing more

Run the gate on every held draft and count failures by reason. Drafts written before a rule changed may be unable to pass. Retire or rewrite them instead of adding to the pile.

## 5. Send and record

A PASS is not permission to send. Get the approval your process requires for that exact text and recipient. Any edit voids the PASS and the approval.

Run the gate again just before sending, since pages and the suppression list can change. After sending, record the time, recipient, content hash, approval reference and provider message id. If the send result is unclear, check the sent folder or provider log before any retry.

Follow-ups go through the same gate. A reply asking to stop updates the suppression list immediately and ends the sequence.

## When to use

- Before queuing or sending a first touch or follow-up.
- Reviewing a batch of held drafts.

## How to use

1. Copy the `cold-outreach-send-gate` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the cold-outreach-send-gate skill on the drafts in `<folder>`. Report pass or fail with reasons and send nothing."
   - "Use cold-outreach-send-gate to build a read-only checker script with one failing fixture per rule."
