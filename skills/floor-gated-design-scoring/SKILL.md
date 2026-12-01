---
name: floor-gated-design-scoring
description: Grade a screen on eight weighted design dimensions, require a minimum in each as well as a high total, and confirm the score against rendered desktop and mobile views.
---

# Floor-gated design scoring

A high average can hide one serious weakness. This rubric gives the top grade only when the total is high **and** every dimension clears its own floor.

## 1. Rubric (100 points)

| Dimension | Max | Floor | Top marks require |
|---|---:|---:|---|
| First-glance clarity | 15 | 13 | Purpose understood in about three seconds, one focal heading, a clear primary action, semantic structure, detail revealed when needed |
| Typography | 13 | 11 | Deliberate font choices, at least three consistent sizes, comfortable line height (about 1.45 to 1.65) and line length (about 55 to 75 characters) |
| Color and contrast | 13 | 11 | Measured contrast (at least 4.5:1 for body text, 7:1 preferred), named color tokens, restrained accents, visible focus states |
| Grid and balance | 12 | 10 | A consistent spacing rhythm, aligned columns and baselines, intentional white space |
| Information density | 12 | 10 | Neither walls of text nor empty space, clear grouping, secondary detail collapsible |
| Visual anchors | 12 | 10 | Imagery or diagrams that help understanding, with text alternatives |
| Motion and feedback | 11 | 10 | Brief purposeful motion, reduced-motion support, visible progress for waits over about two seconds |
| Functional completeness | 12 | 10 | Every control works, no placeholder content, designed loading, empty and error states, desktop and mobile both usable |

**Top grade (A+):** at least 95 total and every floor met. A 95 or higher with a floor breach is capped at A. Otherwise: A at 90, B+ at 85, B at 80, C at 70, D at 60, F below 60.

## 2. Procedure

1. Name the reference style, the focal point and the main visual anchor before building.
2. Plan what the user sees during any slow operation.
3. Measure what can be measured: contrast, broken links, missing alternative text, overflow and heading structure.
4. Render at a desktop size such as 1440x900 and a phone size such as 390x844. Look at the images.
5. Exercise rest, hover, keyboard focus, loading, empty and error states.
6. Score each dimension with a short evidence note: a screenshot, selector or measurement.
7. Fix floor breaches first, then the largest remaining gaps. Re-render and re-score.

For an independent result, give a fresh reviewer the rubric and the rendered views without your own scores.

## 3. Distrust automated grades

A static grader can miss stylesheets loaded from elsewhere or content rendered by scripts, then report a false failure. Before filing a redesign from a very low or blank score, confirm styles loaded and inspect the rendered page.

If you build a grader that fetches web addresses:

- Resolve each address and allow only public ones. Block private, loopback, link-local, cloud metadata and carrier-grade NAT ranges, including IPv6 forms that wrap them.
- Connect to the address you validated.
- Check every redirect and stylesheet link the same way.
- Ignore proxy settings from the environment.
- Cap the number and size of fetched files.

## Never

- Never claim the top grade without looking at both rendered sizes.
- Never score a dimension you could not observe. Mark it unverified, and do not award the grade.
- Never lower a floor to pass a screen.

## When to use

- Polishing a page, app screen or dashboard to a defined bar.
- Comparing design versions on the same criteria.
- A design "looks fine" overall but users struggle with one part.

## How to use

1. Copy the `floor-gated-design-scoring` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the floor-gated-design-scoring skill on this settings page. Show evidence for each score and fix floor breaches first."
   - "Use floor-gated-design-scoring to compare these two mockups at desktop and phone sizes."
