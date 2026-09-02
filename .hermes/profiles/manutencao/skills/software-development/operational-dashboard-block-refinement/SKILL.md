---
name: operational-dashboard-block-refinement
description: Refine individual blocks/cards in dense operational/NOC monitoring dashboards without breaking existing layout. Use when users ask to adjust one dashboard block, internal scrolling, alert/problem lists, compact KPI cards, or remove AI-looking decorative UI from existing dashboards.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, dashboard, monitoring, noc, visual-qa, css, layout]
    related_skills: [frontend-profissional-anti-ia, operational-dashboard-refinement, operational-dashboard-ui-refinement, frontend-browser-qa]
---

# Operational Dashboard Block Refinement

## Overview

Use this skill when refining a specific block/card in an existing operational, NOC, telecom, or troubleshooting dashboard. The goal is to make precise visual/layout changes while preserving the dashboard's existing data, routes, APIs, and surrounding layout.

This skill is especially important when the user is iterating visually and correcting details like block size, scroll placement, content distribution, font size, or decorative elements that look too AI-generated.

## Design Read

Read these tasks as:

`Dense operational dashboard for technicians/operators. Priority: compact, legible, stable layout, clear hierarchy, minimal decoration, and visual verification after every change.`

Avoid treating the task like a marketing redesign. Operational dashboards need controlled density, not decorative polish.

## Workflow

### 1. Identify the exact target block

Before patching CSS/JS:

- Locate the outer card/panel selector.
- Locate the inner content/list selector.
- Identify any neighboring block used as a reference for width/height.
- Check if the card participates in CSS Grid or Flex layout.
- Preserve the current data/rendering path unless the user specifically asks for data logic changes.

### 2. Preserve outer dimensions unless the user asks otherwise

If the user says the block size is correct, lock that in mentally and do not keep resizing the panel.

Change only:

- internal spacing;
- inner wrappers;
- text wrapping;
- scroll container;
- status/message layout;
- subtle visual hierarchy.

Do not change:

- grid placement;
- panel width/height;
- neighbor alignment;
- overall row height;
- data/API structure.

### 3. Fix internal scroll correctly

For a list inside a fixed-size dashboard block:

```css
.panel.problem-block {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.panel.problem-block .title {
  flex: 0 0 auto;
}
.panel.problem-block .problem-list {
  flex: 1 1 auto;
  min-height: 0;
  height: auto;
  max-height: none;
  overflow-y: auto;
  overflow-x: hidden;
}
```

Important:

- Put scroll on the list wrapper, not on each alert item.
- Avoid partial `max-height` values that make the scrollbar appear only halfway down the block.
- In flex/grid parents, `min-height:0` is usually required for the child to shrink and scroll correctly.
- Keep title/header outside the scrollable area if the user expects the list only to scroll.

### 4. If the user says “the scrollbar is in the middle”

Diagnose this as a scroll-container height problem, not as a block-size problem.

Check:

- Is `overflow-y` on a half-height nested wrapper?
- Is there an old `height` or `max-height` overriding the full-height scroll area?
- Does the scroll wrapper use `flex:1` and `min-height:0`?
- Does the scroll wrapper's bottom align close to the panel's bottom, accounting for padding?

Verify with browser/DOM geometry:

```js
const panel = document.querySelector('.panel.prob');
const list = document.querySelector('.panel.prob .problems');
const pr = panel.getBoundingClientRect();
const lr = list.getBoundingClientRect();
({
  panelHeight: pr.height,
  listHeight: lr.height,
  bottomGap: pr.bottom - lr.bottom,
  overflowY: getComputedStyle(list).overflowY,
  scrollHeight: list.scrollHeight,
  clientHeight: list.clientHeight
})
```

The list should occupy the useful height below the title, not half the card.

### 5. Alert/problem list layout

For problem/event cards inside a block:

- Keep each item full width.
- Split information into status, host/equipment, message, and time.
- Keep long interface names readable with `overflow-wrap:anywhere` only where needed.
- Avoid truncating the message if the user complained about cut-off content.
- Do not let alert rows force the outer card to grow.
- Prefer compact event-list styling over large decorative cards.

### 6. Avoid AI-looking decorations

The user strongly dislikes visual elements that look generated or decorative rather than operational.

Avoid unless explicitly requested:

- colored borders on every KPI chip;
- generic `OK`, `INFO`, `ALERTA` pills;
- excessive badges;
- glow, heavy shadows, or colorful gradients;
- decorative status rails that do not encode real operational state.

Use instead:

- sober text weight/color;
- compact spacing;
- clear hierarchy;
- real threshold colors only when established by the dashboard/domain.

## Verification checklist

After each refinement:

- [ ] Container/app restarted if deployed remotely.
- [ ] Health endpoint or equivalent checked.
- [ ] Relevant page route returns 200.
- [ ] Relevant API returns 200.
- [ ] Logs checked for traceback/exception/500/template errors.
- [ ] Browser QA performed on the live page.
- [ ] DOM overflow check performed for target block and neighbors.
- [ ] Outer block dimensions still match any reference block the user mentioned.
- [ ] Scrollbar/list fills the useful height if internal scroll was requested.
- [ ] No text cut-off, overlap, or half-height scrollbar remains.

## Pitfalls

1. **Overcorrecting after user feedback.** If the user says only the internal content is wrong, don't resize the block again.
2. **Applying scroll to the wrong element.** Scroll belongs to the full-height list wrapper, not a short nested container.
3. **Decorating operational signals.** Tags and colored borders can look like AI-generated UI. Keep visual triggers sober and data-driven.
4. **Trusting CSS without browser QA.** Always inspect visually and with DOM geometry before declaring the dashboard fixed.

## References

- `references/operational-dashboard-block-scroll.md` — condensed notes from an iterative troubleshooting dashboard refinement: preserving block size, full-height internal scroll, alert layout, and avoiding AI-looking tags/borders.
