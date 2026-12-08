---
name: generated-shot-claim-lint
description: Lint a shot list before paying for generated images or video, refusing legible-text props and captions the picture will not show, then accept each render only after viewing it.
---

# Generated shot claim lint

Many bad renders are already visible in the script: a shot built around a calendar the model will fill with nonsense glyphs, a caption naming something the prompt barely asks for, a "blank screen" that comes back with invented buttons. Catch these as text, before spending on pixels.

## 1. Lay out the shot list as data

One record per shot: id, caption or narration line, subject, action, props, setting, framing and the full generation prompt.

## 2. Apply three refusal rules

**Rule 1: no shot depends on legible text.** Signs, labels, posters, menus, documents, calendars, clocks, newspapers, notes and screens with words or interface must be angled away, cropped out of focus, blurred or blank. Write that treatment into the prompt itself; the model cannot see your notes. If the viewer must read the words, add them in editing with real type.

**Rule 2: no caption claims what the picture does not show.** Treat the caption as a factual statement about the frame. If the prompt cannot deliver it, change the caption or the shot before rendering.

**Rule 3: what the caption names is the subject.** If the line is about one object, that object leads the frame. Listed as the fourth of six items, it is background detail and may be dropped or replaced.

A text prop in a distant background is a warning, not a refusal. Report warnings separately so they do not block.

## 3. Make the rules run

Write a small script that reads the shot list and exits non-zero on any refusal, printing shot id, rule and the offending words. Have the assembly or render step call it first, so a refused script cannot be rendered by habit.

Give the lint a self-test: for every rule, one shot that must be refused and one similar shot that must pass. A rule that never fires, or fires on everything, is broken.

## 4. Review every render

The lint compares the script with itself. It cannot see that the model served the wrong object for a correct prompt.

1. Open each selected still, or play each clip, at full size. A thumbnail sheet is good for palette and consistency, not content.
2. Check: is the action the one asked for, are bodies and faces intact, did any text or logo appear, does the frame keep the caption's claim?
3. Record accept or reject per shot with the reviewer and the file's hash.

## 5. Keep "generated" apart from "accepted"

- A job status of done means a file was delivered.
- Passing composition or technical checks means the file meets those checks.
- Accepted means someone confirmed the picture shows what it should.

Assembly selects only accepted files, never "the latest successful job", which can silently put a rejected render back in. A shot that cannot be measured or has not been viewed is not a pass.

## When to use

- Before batch-generating shots for a video, storyboard, ad set or illustrated article.
- Renders keep coming back with garbled writing or pictures that do not match their captions.
- A pipeline assembles whatever generation job finished last.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `generated-shot-claim-lint` skill by name.

Example prompts:
- "Use generated-shot-claim-lint on `shots.json` and list every refusal with a proposed rewrite before we render."
- "Use generated-shot-claim-lint to add a self-tested lint step to this video build script."
