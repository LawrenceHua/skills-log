---
name: short-form-video-kpi-scorecard
description: Turn "make it more viral" into a checkable spec and a 100-point scorecard across ten categories, where every keyword in the brief must be verifiable on the finished render with a timestamp.
---

# Short-form video KPI scorecard

A keyword is a promise to check, not a vibe. Each term in a video brief is paired with a viewer effect, a prompt phrasing and a **KPI check** a reviewer can see, time or count on the finished film. A keyword that is not visible in the render scores zero, however well it was prompted.

## Prompt assembly rule

For each generated shot: `[subject + action verb] + [1-2 camera terms] + [1 lighting term] + [1 colour/texture term] + [1 physics/pacing term]`. Concrete physical description works ("slow push-in, shallow depth of field, dust in backlight"); praise words ("cinematic") do not. More than about six stacked modifiers degrades output, so move the rest to the edit.

## The ten categories (10 points each)

1. **Camera and movement.** Named move per shot (push-in, dolly-out reveal, orbit, tracking, rack focus, macro, one-take, locked-off). Pass: at least 4 distinct moves, no two consecutive shots share a move, frame 1 already moving.
2. **Lighting and atmosphere.** Kill flat, shadowless light. Pass: key light source nameable in every hero shot, at least one shot with haze, light shafts or flicker for depth, shadow side genuinely dark in dramatic beats.
3. **Colour and texture.** Pass: a named grade visible in the render, natural skin texture on close-ups (no wax faces), materials behave correctly (metal reflects, glass refracts), a locked palette across a series.
4. **Pacing and physics.** Pass: a visible or audible interrupt at least every 3-5 s, beats of 2-4 s, a speed ramp or slow-motion only on the payoff moment, no floating cloth, hair or liquid on paused frames, one held "breath" beat after the climax.
5. **Curiosity and secrets.** Open a question by second 3, widen it once, pay it off **on screen** before the end. Pass: reviewer can state both question and answer; a callback to the opening image. An unpaid loop is an automatic category fail.
6. **Scale and intensity.** Pass: one scale shot with a human or known-object size reference, one intensity peak that lands on the payoff, a real quiet-to-loud range, stakes (number, deadline, consequence) readable in a paused frame.
7. **Transformation.** Show the change instead of narrating it. Pass: matched before/after framing, at least one transformation continuous on screen (no cut hiding it), counters start and end on verified numbers.
8. **Storytelling.** Pass: a muted single watch lets a reviewer state who wants what, what blocks them, the turn at roughly 45-55 percent, and the payoff; every narrated claim has a visual proof beat; no words-in-boxes slide beats.
9. **Urgency.** Only true urgency. Pass: any deadline or scarcity shown is real and verifiable; urgency concentrates on one call to action in the last 2 seconds. Fabricated urgency is an automatic category fail.
10. **Discoverability.** Pass: the niche search phrase appears in the first spoken and first on-screen line, real names appear in caption and hashtags, 3-5 hashtags including one specific to the story, a series name on screen and in caption, one comment keyword that trades a real resource, a deliberate cover frame readable at phone size with 3 words or fewer.

## Short-form retention preflight

Check the actual bytes before approval, not the plan:

- Frame 0 already shows motion in progress; first cut or visible state change by 1.5 s; new visual information every 1.2-2.2 s.
- Narration begins within about 120 ms of start; first caption or on-screen text by 0.3 s; no caption gap longer than about 0.35 s in the first 3 s.
- Opening on-screen text complements the spoken hook instead of repeating it, and does not spoil the answer.
- Link beats with "but / therefore", not "and then". Renew the stake around 35-45 percent of runtime.

These are internal engineering heuristics, not platform-published quotas; treat platform ranking signals (watch time, early skip rate, sends per reach) as the real test and compare against your own rolling median.

## Automatic fails

Unpaid curiosity loop, fabricated urgency or numbers, slide-deck beats with words in boxes, garbled AI-rendered text inside frames, wax-figure face in a hero close-up.

## Scoring and verdicts

Score **after generation, from the render, with timestamps**; never from the spec. Per category: 10 = all checks pass, 7 = one minor check fails, 4 = core move present but weak, 0 = absent or auto-fail.

- 90-100 exceptional; 75-89 strong (revise the lowest category only); 60-74 competent (rebuild the two lowest); below 60 rebuild and name the three lowest categories and the exact failed checks. Never re-render the same spec.

Tier ladder: **floor** (motion in frame 1, one paid-off loop, interrupts under 5 s, one on-screen transformation, one call to action), **target** (question hook, a signature opener, one cinematic signature shot, a midpoint turn, a planted detail called back, a save-worthy artifact), **top** (seamless loop seam, continuous transformation landing on a music hit, whisper-to-shout range, a thumbnail that works at phone size, passes muted and at half speed).

## Workflow

1. Spec: one question, who wants what, the obstacle, stakes, payoff line, verified numbers.
2. Pick 2-4 keywords per category and attach each to a specific shot.
3. Assemble prompts per shot; generate; edit (interrupts, ramps, overlays added in post, never rendered inside frames).
4. Score from the render; log failed checks by category so the next spec starts from them.

## When to use

- Writing or reviewing prompts and storyboards for AI-generated short videos.
- Turning a vague "more punch" note into specific, checkable changes.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `short-form-video-kpi-scorecard` skill by name.

Example prompts:

- "Use short-form-video-kpi-scorecard to write the shot list and prompts for a 30-second explainer, then score the render I upload."
- "Score this draft out of 100 with timestamps and tell me the two lowest categories to rebuild."
