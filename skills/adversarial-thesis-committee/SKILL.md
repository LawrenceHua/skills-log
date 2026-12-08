---
name: adversarial-thesis-committee
description: Stress-test a thesis or major bet with one shared evidence packet, an isolated counter-case, a pre-mortem, an objection-by-objection ledger and a risk veto before anyone acts.
---

# Adversarial thesis committee

Ask one assistant to argue for an idea and then judge it, and it tends to approve its own argument. This method separates the roles, makes everyone argue from the same facts and leaves a record of what was never answered. It produces a recommendation for a person, not an action.

## 1. Build one evidence packet first

Before anyone argues, collect a single packet that all roles receive and that is not edited during the debate.

- Give every figure a source id and the time window it covers.
- Where data is published later than the period it describes, record both dates. Use only what was knowable at the time of the decision being tested.
- Mark each statement `MEASURED` or `INFERENCE`.
- List the risks the available data cannot answer.

Choose a few evidence lenses that fit the question, for example demand, cost and finances, external conditions, and downside risk.

## 2. The case for

State the strongest thesis that could be proven wrong. Include:

- the claim, and what observation would falsify it;
- what most people currently assume, and why this thesis disagrees;
- the packet entries it rests on.

## 3. The case against, in a separate context

Give a fresh agent or person the evidence packet and the bare claim, not the advocate's persuasive write-up. Ask for a sincere counter-case. A different model family helps. Across repeated reviews, rotate who plays this role. Never let one context both argue for the thesis and sign off on its risk.

## 4. Pre-mortem

Say: "It is a year later and this failed badly." List the three most plausible concrete mechanisms and, for each, the earliest signal you could actually observe.

## 5. Objection ledger

Score every point from the counter-case and pre-mortem as exactly one of:

| Status | Meaning |
|---|---|
| `CONCEDED` | The objection is right; the thesis changes or carries the cost |
| `ANSWERED_WITH_EVIDENCE` | A cited packet entry answers it |
| `UNSETTLED_UNKNOWN` | Nobody can answer it with what is available |

Confident prose with no evidence is not an answer.

## 6. Risk review and veto

Look through three lenses:

- **Cautious:** worst plausible loss, what fails together under stress, what cannot be undone.
- **Balanced:** benefit against risk, compared with doing nothing or keeping the current plan.
- **Ambitious:** opportunity cost, how crowded or late the move is, how large it could safely be.

An unresolved severe downside vetoes the proposal. Record the veto and the reason. Do not let agreement among the other roles override it.

## 7. Output

A short memo: the claim, falsifier, ledger, pre-mortem signals, veto or no veto, unknowns, and the decision a person now has to make. If an objective test exists (an experiment, a held-out evaluation), a debate consensus never overrides its failure. State that nothing has been acted on.

For money, health or legal matters this is a thinking aid, not professional advice.

## When to use

- Before an investment, a large purchase, a product bet or a hard-to-reverse strategy change.
- A proposal has drawn only agreement.
- You want unknowns written down instead of argued away.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `adversarial-thesis-committee` skill by name.

Example prompts:
- "Use adversarial-thesis-committee on our plan to replace the free tier with a trial. Build the evidence packet and show me the gaps before any debate."
- "Use adversarial-thesis-committee to stress-test this thesis, with the counter-case run by a fresh subagent that never sees my pitch."
