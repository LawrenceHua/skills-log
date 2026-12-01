---
name: narrated-data-briefing
description: Build a daily briefing as a live page, a captioned video and a single-voice audio episode from the same read-only data, with checks that stop invented numbers and voice drift.
---

# Narrated data briefing

One data payload feeds three outputs: an interactive page, a narrated video with captions and an audio episode. Local tools can produce all three; get approval before any paid generation.

## 1. Collect read-only

- Give every data block a `source` and an `at` time. Show missing or unreadable data as such, never as zero.
- Financial or usage figures: flag a one-step jump above your threshold as possibly a transfer or data error. Do not describe it as gain.
- Service health: send read-only requests. Separate up, degraded and down, and show the reason.
- Code activity: call commits "commits", not "shipped".
- To-dos: give each a stable id and at most one permitted action.
- News: fetch the article before summarizing, and label model-written summaries so readers check the source.
- Cache fast data briefly and slow data longer, for example 30 seconds and 5 minutes.

## 2. Build chapters

Order by usefulness: opening status, what to do first, live state, recent changes, numbers, news, close. Each chapter has an id, label, duration and content. In video mode, cap lists so cards fit the frame. Put one sentence under each chart saying what it shows and why it matters.

## 3. Write the narration

- Open with one status line, then detail.
- Template data chapters directly from the payload.
- Keep rewritten news short, for example 45 words, and preserve uncertainty: "could" must not become "will".
- Reject any rewritten line containing a number absent from its source, and fall back to a template.
- Keep **caption text** and **spoken text** separately. The spoken form expands symbols, acronyms and names.

## 4. Produce one voice

- Choose one voice and model pair for the whole episode and the video.
- Fail the job if the speech service answers with another pair. If a pair cannot finish, render the whole episode again on the next one.
- Measure median pitch and brightness (spectral centroid) per segment against the episode median. Re-render outliers, with starting limits of 6 percent pitch and 15 percent brightness, at most twice.
- Use one sample rate and speed, fixed short gaps, two-pass loudness normalization per segment and again on the whole file. A common target is -16 LUFS with a -1.5 dBTP peak.
- Time each chapter as a short lead, the audio length and a tail. Cue captions from word timestamps, or split by sentence in proportion to spoken length.
- Transcribe the audio back and compare every number with the script.

## 5. Render the video

- Drive a browser with automation and force the viewport size. Assert every captured frame has exactly that size.
- Keep each frame's real timestamp and assemble using per-frame durations.
- Burn captions from the page's own caption layer on the chapter clock.
- Place narration at the moment the page actually changed chapter, and lower music under speech.
- Check free disk and memory before rendering. Remove frame files only after the output passes.

## 6. Keep the page safe

- Buttons send an action id from a server-owned table. No free-form addresses or shell commands.
- Bind to the local machine. Check the request origin and host and require a custom header. Log each action.
- Insert untrusted text as text, never as HTML.
- Use a cloned voice only with its owner's consent, for the agreed briefing, and record which reference clip was used.
- Build changes beside the live schedule. Switching the live briefing needs the owner's approval.

## Verify

- Every block has a source and time, with no silently empty sections.
- The audio job lists one model and voice, and segment loudness matches closely.
- Frames have the target size and captions line up on at least three sampled chapters.
- Actions reject unknown ids, a missing header and a foreign origin.

## When to use

- Turning dashboards and feeds into a short daily watch or listen.
- An audio episode sounds like more than one speaker.
- Narration sometimes states figures the data does not contain.

## How to use

1. Copy the `narrated-data-briefing` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the narrated-data-briefing skill to plan a daily briefing from my repository activity and service health checks."
   - "Use narrated-data-briefing to find why my episode changes voice partway through."
