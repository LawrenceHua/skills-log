---
name: truthful-product-video-gate
description: Build product pitch videos from a validated facts pack with real screenshots, sourced claims and automatic rejection of placeholder or looping visuals.
---

# Truthful product video gate

AI-assembled pitch videos drift into mock screens, invented competitors, claims that the product is available somewhere it is not, and the same two slides on repeat. Validate the facts before rendering and measure the finished video before review.

## 1. The facts pack

One file per product, validated in code. Reject it unless it has:

- several distinct real screenshots of the product (require at least four) and the real logo, none blank and none a placeholder or diagram stand-in;
- at least one concrete scenario of a real person using it;
- a pricing summary with at least one tier;
- named, real competitors or alternatives, never "Competitor A";
- an availability status. Wording such as "download it from the app store" is allowed only when the status says it is live there **and** the pack holds a link on that store's real domain.

An automatically captured pack stays marked as a draft until a person adds the facts a capture cannot know.

## 2. Compile the story

Let the content set the number of beats (roughly four to nine) instead of forcing one template. Cap narration words to fit the target length (about 165 words for under a minute). Scan the script for invented features, private information and secrets.

## 3. Measure the render

- Sample frames across the video and group near-identical ones. Require several distinct groups, and allow at most one repeat between non-adjacent samples.
- Check for frozen stretches, silence and loudness.
- Prove the loop check fails on a deliberately looping two-slide video.
- If a vision or human review is unavailable, report "inconclusive". Never convert it to a pass.
- Label AI-generated material where the platform requires it. Publishing is a separate, approved step.

## 4. If you capture from a URL

Fetching a user-supplied URL is a server-side request forgery risk. Resolve the host and require every address to be public. Connect to that validated address so a second DNS lookup cannot change it. Re-validate every redirect and subresource, allow only HTTP and HTTPS, and cap size and content type. Use a throwaway browser profile.

## When to use

- Producing a pitch, launch or review video for a web or app product.
- Auditing an automated video pipeline for false claims.

## How to use

1. Copy this folder into `~/.claude/skills/` (personal) or `.claude/skills/` inside a project.
2. Ask Claude Code to use the `truthful-product-video-gate` skill by name.

Example prompts:
- "Use truthful-product-video-gate to draft the facts pack for my product and list what is still unproven."
- "Use truthful-product-video-gate to check `pitch.mp4` for repeated slides and unsupported claims in its script."
