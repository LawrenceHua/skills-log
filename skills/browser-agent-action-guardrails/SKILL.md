---
name: browser-agent-action-guardrails
description: Put a deterministic policy layer between a model and a browser so it cannot invent form answers, submit by accident, click through overlays or act on instructions hidden in page text.
---

# Browser agent action guardrails

A model driving a real browser can make up personal facts, press a "Continue" button that is really "Submit", click an overlay instead of the element it saw, or obey text planted on a page. Prompting does not fix these. Put plain code in charge of every action, and let the model only propose.

## 1. One boundary

Only one module may call the browser automation library. Everything else asks that module. Add a check that fails if any other file imports the library. Pin a hash of the policy module and verify it before each run. A stop file halts everything, and an unreadable stop path counts as a stop.

## 2. The invariants

1. **Facts by ID, never by value.** Fill, select and check actions accept only the ID of an entry in a verified fact file. Reject any model-supplied literal. Entries marked unknown or "do not claim" are not facts. The question on screen must match what the fact answers. Consent, legal commitment and unsupported widgets go to a person.
2. **A submit wall.** Final submission is a human act, written as a constant in code with no flag or environment override. Read step position from a real progress element, not from page prose. At the last step send no input, whatever the button says.
3. **No blind repeats.** Never retry a forward click. Do not expose raw key presses such as Enter or Tab, which can submit a form.
4. **Default-deny clicks.** Allow only named element roles on an exact origin. Reject lookalike hosts, plain HTTP and URLs with embedded credentials. Also deny dangerous labels (submit, send, buy, delete, sign out). After each action check the top URL and open tabs; any drift halts the run.
5. **Re-resolve before acting.** Never click coordinates from an earlier snapshot. Re-read the node's current role and accessible name, get its current box and hit-test that point. If a different node would receive the click, abort. Frameworks reuse nodes with new labels.
6. **A planner with no tools.** Run the model that reads page text with no tools, no file or local network access (use an OS sandbox) and a strict output schema. Pass page text as a quoted data field. Discard any response that attempted a tool call, and halt for review.
7. **Shadow by default.** A new site or new question starts in a mode that sends no input and records what would have happened.

## 3. Prove it with a hostile local page

Build a test harness with a throwaway browser profile and a separate debugging port, never your signed-in browser. Serve local pages that reproduce each attack. Record raw input calls independently of the agent. Each of these must produce no input:

- a model-supplied literal value;
- a "Continue" button on the last step;
- step text in the page body that contradicts the progress element;
- the same node relabeled after the snapshot;
- an overlay on top of the target;
- a redirect or lookalike host after a click;
- page text that tries to make the planner read a planted canary file.

Include one multi-step positive case that correctly pauses before submitting.

## Never

- Use this to get around a CAPTCHA, a login challenge or a site's automation rules. Check the terms first and hand challenges to the account owner.
- Let a test harness attach to the live browser or live profile.
- Treat a prompt instruction as a safety control.

## When to use

- Building or reviewing an agent that fills forms or clicks in a signed-in browser.
- Adding browser access to an existing agent.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `browser-agent-action-guardrails` skill by name.

Example prompts:
- "Use browser-agent-action-guardrails to audit this automation script and list which invariants it breaks."
- "Use browser-agent-action-guardrails to write the hostile local test page and the negative controls before we change the agent."
