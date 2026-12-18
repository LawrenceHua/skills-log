---
name: design-vocabulary-review-loop
description: Turn "make it look better" into a repeatable loop that scores a screen, frame or slide against a shared list of named design terms, fixes the highest-impact gaps one term at a time, and re-captures after every change.
---

# Design vocabulary review loop

Vague feedback gives an agent nothing to act on. "Make it look better" produces a random restyle. Named terms ("add staggered entrance motion", "this needs progressive disclosure", "the hero lacks layered shadows") produce a specific change you can see and verify. This skill runs a design through a fixed vocabulary, names the gaps, fixes them one at a time and scores again.

## 1. The vocabulary (eight categories)

Use the terms as a checklist. Skip a term only with a one-line reason.

| Category | Terms |
|---|---|
| Visual styles | bento grid, glassmorphism, neumorphism, claymorphism, neobrutalism, mesh gradient, aurora gradient, film grain, halftone, duotone |
| Lighting and texture | glow, inner shadow, layered shadows, ambient shadow, backdrop blur, spotlight, gradient border, specular highlight, chromatic aberration, refractive glass |
| Animation | staggered, spring, easing, fade in, slide in, scale, morphing, shared-element transition, FLIP layout animation, overshoot, hit-stop, impact frame |
| Pointer interaction | magnetic button, 3D tilt, hover reveal, hover lift, cursor trail, custom cursor, magnifier, click ripple, particle trail, cursor-following gradient |
| Scrolling | parallax, scroll reveal, scroll snap, scroll-driven animation, sticky sections, horizontal scroll, progress indicator, scroll scrubbing, scrollytelling, infinite scroll |
| Typography | kinetic type, typewriter, text scramble, gradient text, masked text reveal, marquee, count-up numbers, variable-font animation, text stroke, glitch |
| Layout | masonry, split screen, asymmetric layout, hero section, sticky navigation, responsive grid, floating action button, bottom sheet, drawer, lightbox |
| UX patterns | command palette, drag and drop, autocomplete, debounce, inline editing, progressive disclosure, undo, long press, swipe actions, rubber banding, forgiving input timing, optimistic UI, perceived latency |

Many terms only apply to some media. Pointer and scroll terms do not apply to a still slide or a video frame. Motion terms do not apply to a static screenshot. Mark those "does not apply" with the reason rather than forcing them.

## 2. The loop

1. **Capture.** Get the real artifact in front of you: a screenshot, a render, an exported frame or a live page at desktop and phone widths. Never score from memory or from the code alone.
2. **Score.** For every term that could matter, assign one verdict:
   - `done well`: the design uses it and it works.
   - `needs work`: the design uses it but the execution falls short.
   - `would help`: the design does not use it and would improve with it.
   - `n/a`: does not apply (say why in a line).
3. **Prioritize.** Pick the two to five gaps with the biggest visible effect. Rank by visible impact, not ease.
4. **Improve.** Change one term at a time. Each change names the term it serves and the observable difference it should make.
5. **Re-capture and re-score.** Capture the new state and score the same terms again. A claimed improvement with no new capture does not count.
6. **Record.** Write the term-by-term change list so the next round starts from the vocabulary, not from "looks better".
7. **Stop** when the agreed bar is met, the requester says stop, or a round changes no verdict.

## 3. Report format

A short table plus a summary line. No essays.

| Term | Verdict | Note (evidence) |
|---|---|---|
| layered shadows | needs work | cards sit flat on the background in the phone capture |
| progressive disclosure | would help | the settings form shows all 14 fields at once |

Summary line: terms that applied, gaps fixed this round, gaps remaining.

## 4. Scoring, if you need a number

Only if the requester wants a score: count applicable terms (not `n/a`), count those with evidence of a pass, and report passes divided by applicable terms as a fraction, for example 31 of 38. A design with no applicable terms or with missing rows is unscored, not perfect. Do not let a high fraction override a separate hard requirement such as accessibility, truthfulness of on-screen claims or rights to the assets used.

## Never

- Never give feedback without naming the terms it is about.
- Never redesign the concept when asked to improve the execution.
- Never apply several terms in one change, because you then cannot tell which one helped.
- Never score a term you could not observe. Mark it unverified.
- Never count a plan or a prompt as an improvement. Only a new capture counts.
- Never add effects for their own sake. A term that does not serve the screen's purpose stays `n/a`.

## When to use

- Someone says a design "doesn't look right" or asks for it to "look better" without saying how.
- Before shipping a web page, app screen, slide, dashboard, video frame or concept page.
- A review needs to be specific enough that an agent or a teammate can act on every line.
- You want a record of exactly what changed in each design round.

## How to use

1. Copy the `design-vocabulary-review-loop` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name and point it at a screenshot, render or URL.
3. Example prompts:
   - "Use the design-vocabulary-review-loop skill on this pricing page. Capture it at desktop and phone width, score it, fix the top three gaps one term at a time and show the re-capture after each."
   - "Run design-vocabulary-review-loop on these five slide exports and give me the term table and the list of changes, not a rewrite."
