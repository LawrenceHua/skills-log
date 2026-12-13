---
name: catalogue-count-parity-probe
description: Check that a live listing page, a headline count or ratio elsewhere on the site, and the unique products behind the listed links all agree, at desktop and mobile widths, read-only.
---

# Catalogue count parity probe

Use this when two public pages describe the same live set of items, for example a listing grid and a "N of M available" stat on another page. The verdict covers what the pages advertised at the moment of observation. It says nothing about logged-in behaviour, payments or later changes.

## Capture two independent viewports

1. Record the listing URL, the page holding the metric, the exact metric label, the product scope and the expected link route patterns.
2. Use a fresh anonymous browser context per width (for example 1440 and 390 px), with form submission, sign-in and service workers blocked. Visit both pages in the same time window at each width.
3. For every visit record UTC time, requested and final URL, HTTP status, width and any cache or build headers. If the final URL is not the intended page, or an interstitial, challenge or partial render appears, the observation is INCONCLUSIVE; do not compare it.
4. Scope the card selector to the live grid. Start from visible rows and extract each row's heading and its product link together. Exclude featured repeats, navigation, hidden responsive copies and filtered-out entries according to the listing's visible scope. Rows with a missing or ambiguous link stay in the capture so they fail the check. Resolve pagination, or report incomplete coverage.
5. Read the value attached to the exact visible metric label. Record every match for that label. If the label claims the whole live set as a ratio, capture both numbers. Capture the listing's own live count claim too. Other metrics, filtered totals and unrelated ratios are out of scope.

## Derive one key per linked entity

- Prefer a stable product ID when the card and the destination demonstrably identify the same item. Otherwise map the destination to its canonical product route.
- If cards link through a sign-in wrapper, decode the destination parameter once and validate it against the intended origin and allowed routes. Direct links resolve to a same-origin route. The same product must produce the same key either way.
- Keep identity-bearing query parameters; drop tracking parameters and fragments.
- Reject blank, generic, malformed and out-of-scope targets. Store the visible title and sanitized link beside each key for audit. If no stable key is evidenced, leave it null so it fails.
- A repeated key fails even when titles differ and the displayed total matches the raw row count. Desktop and mobile must yield the same key set; order may differ.

## Compare the captures offline

Write `capture.json` with top-level keys `desktop` and `mobile`. Each holds `width` (integer), `catalogue_status`, `metric_status`, `catalogue_counts` (array of all scoped live counts), `metric_values` (array of matches, each `[count]` or `[count, count]`) and `cards` (objects with `title`, `href`, and an independently resolved `key`, null if unresolved). Run:

```sh
python3 - capture.json <<'PY'
import json, sys
from collections import Counter

capture = json.load(open(sys.argv[1], encoding="utf-8"))
errors, sets, widths = [], {}, []
for surface in ("desktop", "mobile"):
    d = capture[surface]
    widths.append(d["width"])
    if d["catalogue_status"] != 200 or d["metric_status"] != 200:
        errors.append(f"{surface}: response")
    cards = d["cards"]
    keys = [c.get("key") for c in cards]
    ok = [k for k in keys if isinstance(k, str) and k.strip()]
    bad_fields = any(
        not isinstance(c.get(f), str) or not c[f].strip()
        for c in cards for f in ("title", "href")
    )
    if len(ok) != len(cards) or bad_fields:
        errors.append(f"{surface}: unresolved")
    tally = Counter(ok)
    if any(n > 1 for n in tally.values()):
        errors.append(f"{surface}: duplicate")
    sets[surface] = set(tally)
    total = len(tally)
    counts = d["catalogue_counts"]
    if not total or not counts or any(type(c) is not int or c != total for c in counts):
        errors.append(f"{surface}: catalogue count")
    m = d["metric_values"]
    if len(m) != 1:
        errors.append(f"{surface}: missing or ambiguous labelled metric")
    elif len(m[0]) not in (1, 2) or any(type(v) is not int or v != total for v in m[0]):
        errors.append(f"{surface}: metric count")
    print(json.dumps({"surface": surface, "cards": len(cards), "unique": total, "metric": m}))
if not all(type(w) is int and w > 0 for w in widths) or widths[0] <= widths[1]:
    errors.append("expected distinct desktop and mobile widths")
if sets["desktop"] != sets["mobile"]:
    errors.append("desktop/mobile entity sets differ")
print(json.dumps({"parity": not errors, "errors": errors}))
sys.exit(1 if errors else 0)
PY
```

The script checks the join only. Audit the route mapping and the final URLs yourself before trusting its exit code.

## Rehearse failure, then report

- Run the check on copied captures that are deliberately wrong: a wrong metric count, a duplicate key under a different title, a missing labelled metric with an unrelated ratio still present, a card with no link, and two sets of equal size but different members. Each must fail. A clean capture must pass.
- Save UTC time, widths, response and cache data, the label and observed values, row and unique totals, duplicates, unresolved rows, set differences and a hash of the capture and script.
- If a scheduled re-observation is required, report it separately with its own start, cadence, end and run evidence. A single pass covers one moment.

## Never

- Never hard-code a previous total or borrow a number from a different label.
- Never treat a sign-in path, a display title, an anchor count or an HTTP 200 as product identity.
- Never infer authenticated behaviour, payment or a completed scheduled hold from listing parity.
- Never submit forms, sign in, run a product, call paid APIs or change production during this check.

## When to use

- A public listing and a stat, badge or ratio elsewhere claim to describe the same live set.
- You are dogfooding a site before a launch and want a falsifiable number check, not a visual impression.
- Desktop and mobile layouts render different DOM and might list different items.

## How to use

1. Copy the `catalogue-count-parity-probe` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name.
3. Example prompts:
   - "Use the catalogue-count-parity-probe skill on my directory page and the '12 of 14 live' stat on my home page. Capture at 1440 and 390 px and show me the failing rehearsals first."
   - "Use catalogue-count-parity-probe to tell me whether the card count, the stat and the unique product links agree. Report INCONCLUSIVE if any page redirects."
