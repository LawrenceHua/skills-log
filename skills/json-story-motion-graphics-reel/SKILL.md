---
name: json-story-motion-graphics-reel
description: Build a designed vertical explainer video at zero generation cost from a single JSON story, rendered frame by frame in a headless browser, with measured audio loudness and a receipt that binds the film to its inputs.
---

# JSON-story motion-graphics reel

A recipe for 1080x1920, 30 fps explainer, brief, pitch or report-to-video films that look designed rather than filmed, with no paid generation. It renders type, shape and data, not people. If the deliverable needs a real person or a real product screen, record that instead.

## 1. Write the story as data, never as code

One JSON file is the whole film. Keep these fields separate so retiming never touches content:

- `slug`, `duration_s`, `fps`, `width`, `height`, `accent` (a color triplet)
- `sections`: each with `start`, `id`, a `scene` kind, `chapter`, `title` and its `cues`
- `cues`: each with `t` (seconds from film start), the on-screen `text`, and a `src` pointing to the evidence line that backs it
- `music`: a file path and its license
- `footer`: the provenance line that stays on screen

Timing lives only in `start` and `t`. To change the length, remap those and nothing else. Every cue carries a source and the build refuses to render an unsourced cue, so the film cannot drift from its evidence.

## 2. Ban names, keep numbers

Keep a small list of banned words (private names, internal project names) and fail the check if any string in the story, including a `src` path, matches. Filenames leak private names far more often than titles do. In the same check, verify every number shown against the ledger that backs it. A number with no ledger line is a warning to resolve, not to ship.

## 3. Render with a headless browser, not a video library

Draw each frame in HTML and CSS, drive it with a timeline library, and capture frames at the target size. Real typography, gradients, easing and blur come free; an image-library or command-line-only pipeline ends up faking layout and looks like slides.

- One HTML template, parameterized by the story. Cache-bust on the template's hash so a stale render is impossible.
- Animate with transforms and opacity only; animating layout properties drops frames and shifts text.
- Render deterministically: no random numbers, no wall-clock time, no network fonts. Self-host every font, or the output changes when the network does.

## 4. Audio in two passes, then measure

Build the silent film first, mux music under it second, then measure. Never mix by ear.

- Target about -14 integrated LUFS with true peak at or under -1.0 dBTP for social platforms.
- Normalize the music bed, then duck it roughly 8 to 10 dB under any voice.
- Fail the build if loudness is more than 1 LU off target or the true peak exceeds the ceiling.
- Use one loudness tool for both measuring and gating; two tools can disagree on the same file.

## 5. QA as a receipt

Write a receipt JSON beside every film: width, height, frame rate as a rational, exact duration, audio present, integrated loudness, true peak, pass or fail, and the SHA-256 of the film, the story and the template. Verify the receipt against the actual bytes before anyone sees the file. A film whose receipt does not match its hash is not delivered.

## 6. Scene grammar that reads on a phone

- One idea per section, six to nine seconds. Two ideas is two sections.
- A persistent chapter rail across the top with the current chapter lit.
- Land data as bars, tiles or a ring, never as a paragraph: number large, label small, source in the footer.
- Sub-text stays tiny or absent. If the viewer must read a sentence, the shot failed.
- Close on one sentence and the logo. No thank-you slide.

## 7. Rehearse before the full render

Render four or five stills at the section starts and look at them. A full render can take many minutes; a still takes seconds. Fix collisions in stills, then render once.

## What this does not do

It does not generate footage, faces or product UI. For a person, use a licensed avatar or a real recording; for product UI, use a real screen capture. Generated screens produce garbled text that viewers spot immediately.

## When to use

- Turning a report, metrics summary or announcement into a vertical short without paying for generation.
- You want repeatable films where every on-screen claim traces to a source.

## How to use

1. Copy this folder into `~/.claude/skills/` for personal use, or into `.claude/skills/` inside a project.
2. Ask Claude Code to use the `json-story-motion-graphics-reel` skill by name.

Example prompts:

- "Use json-story-motion-graphics-reel to turn this monthly metrics summary into a 60-second vertical film: write the story JSON first, with a source for every cue."
- "Use json-story-motion-graphics-reel to design the QA receipt and loudness gate for our existing render script."
