---
name: screenshot-layout-defect-gate
description: Run six numeric layout checks on a rendered page's DOM geometry, confirm them against screenshots, and report each as PASS, FAIL or NOT RUN.
---

# Screenshot layout defect gate

"No horizontal overflow" leaves plenty of broken layouts: a half-blank screen, one column ending far above the other, a label cut off, a choice already made for the user. This gate measures those directly. The same page, data, browser and viewport should give the same numbers. It adds to your horizontal overflow check and does not replace it.

## Method

1. **Load the page in a real browser** at a desktop viewport (for example 1440x900) and a phone viewport with mobile emulation (for example 390x844), using empty storage and no input. Wait for content and fonts. If content loads or fades in on scroll, scroll to the bottom and back to the top first, or it will be measured as empty space.
2. **Capture** a viewport screenshot, the geometry below and then a full-page screenshot, from the same page state at scroll position 0.
3. **Run every check.** The script returns measurements; apply the fail rules in the table to them. Each check is `PASS`, `FAIL` with the measured number and element, `NOT RUN` with the reason, or `N/A` where the table or judgement calls allow it.
4. **Look at the screenshots** to confirm each failure and to catch what geometry misses.
5. **Fix, reload and rerun** the whole gate.

**Verdict:** any `FAIL` gives `FAIL`. Otherwise any `NOT RUN` gives `INCOMPLETE`. `PASS` needs every applicable check to pass. A missing screenshot, a script error or a selector that matches nothing is `NOT RUN`, never a pass.

## Geometry

Run in the page, as the body of an async function (for example inside your automation tool's evaluate call). It needs a recent browser for `checkVisibility` with these options. Set the first three constants for each page.

```js
const root = document.body;     // the main content pane if there is a sidebar, or the sidebar hides a void beside it
const columnSelectors = null;   // check 2, for example ['#main', '#aside']; null reports NOT RUN
const fold = innerHeight;       // the top edge of a fixed bottom bar if there is one

if (scrollY !== 0) throw new Error('Scroll to the top first');
await document.fonts.ready;
const page = document.documentElement;
const name = el => el.outerHTML.slice(0, 80);
const shown = el => el.checkVisibility({ opacityProperty: true, visibilityProperty: true });

// The part of rectangle r left on screen horizontally and inside every clipping or scrolling ancestor
const visiblePart = (el, r) => {
  let { top, bottom } = r;
  let left = Math.max(r.left, 0), right = Math.min(r.right, page.clientWidth);
  for (let p = el; p && p !== document.body; p = p.parentElement) {
    const s = getComputedStyle(p), b = p.getBoundingClientRect();
    if (s.overflowX !== 'visible') { left = Math.max(left, b.left); right = Math.min(right, b.right); }
    if (s.overflowY !== 'visible') { top = Math.max(top, b.top); bottom = Math.min(bottom, b.bottom); }
    if (s.position === 'fixed') break;
  }
  return { left, right, top, bottom };
};

// items: el = element, r = full rectangle, v = visible part
const items = [];
const add = (kind, el, r) => {
  const v = visiblePart(el, r);
  if (v.right - v.left > 1 && v.bottom - v.top > 1) items.push({ kind, el, r, v });
};
const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
for (let n; (n = walker.nextNode()); ) {
  if (!n.textContent.trim() || !shown(n.parentElement)) continue;
  const range = document.createRange();
  range.selectNodeContents(n);
  for (const r of range.getClientRects()) add('text', n.parentElement, r);
}
for (const [kind, sel] of [['control', 'input,select,textarea,button'], ['media', 'img,svg,canvas,video']]) {
  for (const el of root.querySelectorAll(sel)) if (shown(el)) add(kind, el, el.getBoundingClientRect());
}

// 1. largest vertical gap, as a share of viewport height
const box = root.getBoundingClientRect();
let end = box.top, gap = 0, gapTop = box.top;
const measureGap = to => { if (to - end > gap) { gap = to - end; gapTop = end; } };
for (const { v } of [...items].sort((a, b) => a.v.top - b.v.top)) {
  measureGap(v.top);
  end = Math.max(end, v.bottom);
}
measureGap(Math.max(box.bottom, innerHeight));

// 2. difference between the content bottoms of two side-by-side columns
const columnTail = () => {
  if (!columnSelectors) return 'NOT RUN: no column selectors';
  const cols = columnSelectors.map(s => document.querySelector(s));
  if (cols.length !== 2 || cols.some(c => !c || !shown(c))) return 'NOT RUN: column missing or hidden';
  const [a, b] = cols.map(c => c.getBoundingClientRect());
  const overlap = Math.min(a.right, b.right) - Math.max(a.left, b.left);
  if (overlap > Math.min(a.width, b.width) / 2) {
    return a.top >= b.bottom - 1 || b.top >= a.bottom - 1
      ? 'N/A: columns are stacked' : 'NOT RUN: columns overlap, check the selectors';
  }
  const bottoms = cols.map((c, i) =>
    Math.max([a, b][i].top, ...items.filter(it => c.contains(it.el)).map(it => it.v.bottom)));
  const height = Math.max(...bottoms) - Math.min(a.top, b.top);
  if (height <= 0) return 'NOT RUN: both columns are empty';
  const tail = Math.abs(bottoms[0] - bottoms[1]);
  return { tail, share: tail / height };
};

// 4. text lines and controls cut by the fold
const cut = items.filter(({ kind, r, v }) =>
  kind !== 'media' && v.top < fold - 2 && v.bottom >= fold - 2 && r.bottom > fold + 2);

// 5. clipped or scrolled-off horizontal content
const clipped = [root, ...root.querySelectorAll('*')].filter(e =>
  shown(e) && e.clientWidth > 1 && e.clientHeight > 1 && e.scrollWidth > e.clientWidth + 2 &&
  getComputedStyle(e).overflowX !== 'visible');

// 6. choices already made
const preset = [
  ...document.querySelectorAll('input[type=radio]:checked, input[type=checkbox]:checked, ' +
    '[aria-checked="true"], [aria-selected="true"]:not([role=tab])'),
  ...[...document.querySelectorAll('select')].filter(s =>
    [...s.selectedOptions].some(o => o.value && !o.disabled))
];

return {
  viewport: [innerWidth, innerHeight],
  gapShare: items.length ? gap / innerHeight : 1, gapTop,          // 1
  columns: columnTail(),                                           // 2
  heightRatio: page.scrollHeight / page.clientWidth,               // 3
  cut: cut.map(({ el, r }) => ({ el: name(el), top: r.top, bottom: r.bottom })),
  clipped: clipped.map(e => ({ el: name(e), scrollWidth: e.scrollWidth, clientWidth: e.clientWidth })),
  preset: preset.map(name)
};
```

Compare `viewport` with the size you set. On a phone viewport, a different width usually means a missing viewport meta tag or content wider than the screen. Fix that first, because the fold and the ratios depend on it.

## Checks

The thresholds are adjustable heuristics, not standards. Set them per product, record the values used, and do not loosen one just to pass a page.

| Check | How computed | Starting fail rule | Known-bad page (negative control) |
|---|---|---|---|
| 1. Large empty vertical area | Sort the visible parts of text, controls and media by top edge; take the largest uncovered gap over viewport height | `gapShare > 0.30` | Heading, then an empty block of `height: 60vh`, then a footer |
| 2. Lopsided two-column tail | For each named column, find the lowest bottom of its visible content, not of the column box, which grid and flex often stretch to equal height. Tail = difference between the two bottoms; share = tail over the distance from the higher column top to the lower content bottom | share `>= 0.25` and tail `>= 300px` | Two-column grid with one line on the left and a 1200px block of text on the right, with both selectors set |
| 3. Tall mobile page | `scrollHeight / clientWidth` of the document at the phone viewport; `N/A` at desktop | ratio `> 3.5` | A 390px-wide page holding 2000px of stacked cards |
| 4. Content cut at the fold | Text line rectangles (`Range.getClientRects()`) and controls that straddle `fold` | any without an approved exception | A button with `position: absolute; top: calc(100vh - 10px)` |
| 5. Clipped scroller labels | `scrollWidth > clientWidth + 2` where `overflow-x` is not `visible` | any without an approved exception | A 120px row with `overflow-x: auto`, `white-space: nowrap` and a long run of tab labels |
| 6. Preselected choice | Checked or selected state before any input | any in a decision the user should make | A booking form whose first time slot has `checked` |

## Judgement calls

- **Check 1:** a deliberately short page, such as a sign-in form or an error page, can fail. Approve it by page, not by raising the threshold.
- **Check 2** needs the two column selectors. Record `N/A` for a page declared single-column, with that declaration, or where the columns are meant to stack. Stacking at a width that should show two columns is a defect. A missing selector is `NOT RUN`.
- **Check 3:** feeds and long articles are expected to be long. If the app scrolls inside an inner element, measure that element's `scrollHeight`; otherwise the document reads as one screen.
- **Check 4:** scrolling pages can cross the fold legitimately. Exceptions must be listed by element.
- **Check 5:** allow a carousel only if the screenshot shows a clear cue that more content exists. Ellipsis truncation and decoration that runs past a clipped edge are also reported; approve them by element.
- **Check 6:** saved preferences and sensible settings defaults are fine. Choices such as a plan, time slot, consent box or add-on should start empty. A `select` is reported when its selected option is enabled and has a value. An option without a `value` attribute uses its label as the value, so give a "Choose one" placeholder `value=""`.
- **Not seen by the script:** CSS background images, pseudo-element content, text directly inside a `display: contents` element, anything inside iframes or shadow roots, and content below the visible part of an inner scroll area. If the page relies on them, mark the affected check `NOT RUN` and inspect by eye.
- **Can hide a void:** a large decorative `svg`, `canvas`, image or video counts as content. Confirm check 1 on the screenshot.

## Prove the gate fails

Before first use, and after changing the script or a threshold, run each known-bad page, with a `width=device-width` viewport meta tag. Its check must come out as `FAIL`. Also run one clean two-column page that passes with both selectors set. Remove the column selectors once and confirm check 2 reports `NOT RUN` and the verdict is not `PASS`.

## When to use

- Before calling a page or web view done.
- After layout, spacing, content length or responsive changes.
- A screen passes overflow and unit checks but looks broken.

## How to use

1. Copy the `screenshot-layout-defect-gate` folder into `~/.claude/skills/` for personal use, or `.claude/skills/` inside a project.
2. Ask Claude Code to use the skill by name. It needs a browser automation tool that can screenshot and run JavaScript.
3. Example prompts:
   - "Use the screenshot-layout-defect-gate skill on the pricing page at desktop and phone sizes, and show each number."
   - "Use screenshot-layout-defect-gate to build the six known-bad pages and prove every check fails on its page."
