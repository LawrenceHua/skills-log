---
name: proof-first-technical-demo-reel
description: Plan, capture, animate, and gate a short vertical (9:16) technical or build-in-public demo reel so it proves a real run instead of showing static slides, using real-capture-first framing, a seven-beat proof arc, a half-resolution animatic pre-gate, and sixteen non-advisory pass/fail checks.
---

# Proof-first technical demo reel

Short technical and build-in-public videos often degenerate into "cards with particles": static slides talking *about* a tool or model while never showing it run, with unreadable small terminal text, invented punchlines, or text hidden behind platform UI overlays. This method requires capturing a real run before writing a script, structuring a tight proof arc, gating a cheap grey-box animatic before final rendering, and enforcing sixteen hard pass/fail gates bound by file hash.

## 1. Capture the real moment before writing a word

Ask: *"What will the viewer actually see happen?"* If the answer is "a diagram" or "bullet slides", you do not have a demo reel yet.

1. **Run the real thing and record it.** Screen-record the actual tool, model, or product running, cropped for `9:16` vertical framing.
2. **Measure final-render cap height, not editor font size.** Test a single cropped frame at the final `1080x1920` output width and verify pixel cap height: supporting text `>= 34 px`, hero or spoken numbers `>= 56 px`, and the hook's hero number `>= 120 px`.
3. **Find a real surprise, failure, or batch stat.** Look for a genuine bug catch, before/after contrast, or measurable batch run (for example 50 real tasks). Never stage or fabricate an output; if the run is dull, pick a sharper task rather than faking the result.

## 2. Write the seven-beat proof sheet

| Beat | Window | What it must show |
| --- | --- | --- |
| Hook | `0–1.5 s` | The conflict or mistake already moving at frame 0, understandable with sound off by `1.5 s` (ideally an object showing the contradiction by `~1.0 s`) |
| Stakes | `3–8 s` | Why the failure matters and what would break if missed |
| Real quote / funny beat | `4–10 s` | An authentic absurd output or error in the tool's **exact captured words** (never an invented punchline) |
| How it works | `8–20 s` | A short 3D or parallax walkthrough built from the run's own artifacts (real terminal frames, receipt JSON, measured metric blocks) rather than generic floating glass slabs |
| Escalation | `20–30 s` | Scale up to a batch or harder test with real numbers; scrolling logs act only as background texture behind one readable hero counter |
| Honest twist | `25–35 s` | State the real limitation or what the checker still misses |
| Payoff + CTA | Last `25%` | One receipt-backed final stat plus a concrete question or takeaway |

## 3. Build the shot list and gate a grey-box animatic first

For each shot, record duration, source (`real_capture | motion | generated`), camera move (`3d_camera | push | whip | pan | match`), voiceover line, caption band, sound effect, and transition with its shared visual element.

- **Limit shot stasis and text density:** Change key visual state at least every `3.0 s`. Keep hook shots to at most `4` lines of terminal or body text; elsewhere at most `6` lines with one line highlighted.
- **Motivated transitions only:** Use match cuts only when the shared element preserves its meaning across the cut, or use beat-synced hard cuts, whips, or screen fly-throughs. Avoid plain crossfades.
- **Pre-gate at half resolution:** Render a fast `540x960` grey-box animatic with scratch voiceover and run the structural, motion, cap-height, safe-zone, and seam-crop checks **before** spending time or credits on final assets.

## 4. Assemble with strict typography and audio rules

- **Artifact-built visuals:** Composite real screen captures directly; build any 3D camera parallax from actual logs, receipts, or measured bars rather than generic decorative geometry. Check that every 3D label still meets cap-height floors at its farthest camera distance, or drop the label.
- **Generated inserts as last resort:** Only use generated clips where real capture cannot show the scene, keep them in the same visual language, prompt for zero in-frame text or logos, and add clean typography in post.
- **Captions:** Bold high-contrast type (`56–72 px`, crisp stroke, no heavy box) in complete 2–5 word phrases, never ending a cue on a trailing comma, and never overlapping key content.
- **Audio:** Duck a royalty-free music bed under voiceover, use `4–6` distinct sound effects (more turns cheesy) synced to visual hits, target `-14 LUFS` with true peak `<= -1 dBTP`, and time transitions from ASR word timestamps on the final mix.

## 5. Enforce sixteen hard pass/fail gates (none advisory)

Write a `gates.receipt.json` bound to the final video's SHA-256 hash. Any single failure blocks release:

| Gate | Requirement |
| --- | --- |
| G1 | At least `40%` of runtime is verified real capture (tracked per shot) |
| G2 | Frame 0 key content is at `100%` opacity (no fade-in from grey) with real motion in frames `0–15` (measured inside the key-region mask, excluding background particles) |
| G3 | Conflict or contradiction is readable with the sound off by `1.5 s` |
| G4 | No span longer than `3.0 s` with key-region SSIM `> 0.97` (background drift/particles do not count) |
| G5 | At least `3` motivated transitions, each with a named shared element that keeps its meaning |
| G6 | At least `1` true parallax 3D camera move (not a flat 2D zoom/pan), with labels meeting G7 at farthest distance |
| G7 | Final `1080`-wide render cap heights: supporting `>= 34 px`, hero/spoken number `>= 56 px`, hook number `>= 120 px`; hook `<= 4` lines, elsewhere `<= 6` |
| G8 | Key content fills at least `55%` of the safe zone and at most `25%` of the frame is empty |
| G9 | Caption/key-content IoU equals `0` and no caption cue ends in a trailing comma |
| G10 | Every displayed number traces to a receipt or source, and every quoted model/tool line matches the exact capture verbatim |
| G11 | Receipt-backed payoff stat and CTA question appear in the last `25%` |
| G12 | Loudness (`-14 LUFS`), true peak (`<= -1 dBTP`), `4–6` distinct SFX, `>= 4` synced hits, transcript WER `< 5%`, first word unclipped |
| G13 | `1080x1920`, `30 fps` constant frame rate, A/V sync within 1 frame, duration `35–50 s` |
| G14 | Required disclosures, source links, and topic freshness verified |
| G15 | Every readable glyph (not just captions) sits inside the platform safe zone (for example `x: 65–1015`, `y: 269–1248` on `1080x1920`) |
| G16 | Zero cropped card or element entrances on transition seam frames |

Finish with a human review of the exact SHA-256 file, its gate receipt, and known flaws before publishing.

## Never

- Never downgrade any of G1–G16 to "advisory" to ship a failing draft.
- Never let background particles or subtle gradients satisfy a motion or non-static frame check.
- Never invent a punchy quote for a tool or model when the real capture said something else.
- Never measure terminal readability by editor font size instead of final `1080`-wide pixel cap height.
- Never publish without explicit human approval bound to the final file's SHA-256 hash.

## When to use

- Planning, scripting, or reviewing a short vertical (9:16) software demo, benchmark result, or build-in-public explainer reel.
- Turning a slide-heavy technical explainer into a proof-driven video with measurable visual and audio quality gates.

## How to use

1. Copy the `proof-first-technical-demo-reel` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `proof-first-technical-demo-reel` skill by name.
3. Example prompts:
   - "Use the proof-first-technical-demo-reel skill to turn our recorded benchmark run into a 7-beat sheet and shot list ready for a 540x960 grey-box animatic."
   - "Use proof-first-technical-demo-reel to audit `demo.mp4` against gates G1 through G16 and write a SHA-bound `gates.receipt.json`."
