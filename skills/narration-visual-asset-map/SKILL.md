---
name: narration-visual-asset-map
description: Before rendering an explainer video, give every narration line a specific visual that shows its claim, then check the story muted and audio-only.
---

# Narration-to-Visual Asset Map

Explainers go weak when the voice makes claims the picture does not show: stock footage, one background carried across several lines, or a text card standing in for a mechanism. Plan the pictures line by line before spending on rendering.

## Method

1. **Split the script into lines**, one claim each. Split any line that claims two things.
2. **Build the map** with these columns: line number, narration, claim, visual asset, asset type (real capture, real run, purpose-built graphic), source and status.
3. **Name an asset that depicts the claim itself.** "The tool books the ticket" needs the booking happening, not a person at a laptop.
4. **Reject weak rows.** No generic stock under a claim, no asset reused across lines to fill time, no mood footage for a mechanism. A caption or data card may accompany an asset but does not replace it.
5. **Keep evidence real.** A claimed result is shown by the genuine run, with numbers from that run. Label a mock-up as a mock-up. If a claim cannot be shown or sourced, rewrite or cut the line.
6. **Count coverage.** Report lines, unique assets and unmapped lines. Aim for about one unique asset per line, and render nothing with unmapped lines.
7. **Render, then run two passes.**
   - **Muted:** watch with no sound. Every claim should be visible.
   - **Audio only:** listen without looking. Every essential claim should be audible, with nothing important shown only in an unnamed visual.
8. **Fix the row that failed**, replacing its asset or rewriting its line, and repeat both passes on the new render.

## A story order that works

Hook (the news, with proof on screen), twist (what reverses the obvious reading), contrast (old way and new way, both shown), mechanism in pictures, real demo, the catch (a limitation as its own beat before the end), closing image and one call to action.

## Example row

| # | Narration | Claim | Asset |
| --- | --- | --- | --- |
| 4 | "Payments wait for you." | The agent cannot pay alone | Screen capture of the run paused at an approval prompt |

## When to use

- Scripting a product, research or tool explainer before rendering.
- Reviewing a draft that sounds right but looks like filler.

## How to use

Copy this folder to `~/.claude/skills/narration-visual-asset-map/` for personal use, or `.claude/skills/narration-visual-asset-map/` inside a project. Then ask Claude Code to use the skill by name.

Example prompts:

- "Use narration-visual-asset-map on this 60-second script and list every line that has no honest visual."
- "Use narration-visual-asset-map to check this rendered explainer muted and audio-only."
