---
name: operational-dashboard-visual-refinement
description: Use when refining operational/NOC/telecom monitoring dashboards for a professional, non-AI look, especially dense equipment dashboards with cards, KPIs, RF/telecom metrics, tables, and problem panels.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, dashboard, monitoring, noc, telecom, visual-qa, anti-ai-slop]
    related_skills: [frontend-profissional-anti-ia, monitoring-dashboard-iteration, frontend-browser-qa]
---

# Operational Dashboard Visual Refinement

## Overview

Use this skill when improving existing monitoring dashboards so they look professional and operational instead of AI-generated or template-like. The target is a compact NOC/operations interface: clear hierarchy, strong labels, high data density, low decoration, and real browser QA.

This skill is especially useful for dashboards with equipment cards, RF/telecom values, switch tables, status blocks, problem lists, and remote-access layouts.

## Design Read

Read these screens as:

`Dashboard NOC/telecom for operators, compact and high-legibility, with professional enterprise visuals and minimal decoration.`

Prioritize:

- fast scanning;
- clear online/offline/problem status;
- strong labels and values;
- consistent grids;
- no generic purple/blue AI gradients;
- no excessive glow, pills, hero spacing, or decorative badges;
- QA in the browser before claiming done.

## Workflow

1. Locate route, template/component, API endpoint, and container/service.
2. Inspect current DOM/CSS before patching. Preserve data and existing interactions.
3. Apply a focused visual layer rather than rewriting business logic.
4. Add a marker comment for the deployed visual revision.
5. Restart/reload the app as needed.
6. Validate:
   - container/service health;
   - page HTTP status;
   - API status and expected row/item count;
   - logs for traceback/exception/template/500 errors;
   - browser visual QA with real data.
7. Iterate on visible issues: clipping, overlap, weak contrast, empty buttons, broken icons, inconsistent widths.

## Visual Rules for Professional Monitoring Dashboards

### Light/white dashboard preference

If the user asks for the dashboard in white or says "cor branca mesmo":

- keep cards/blocks white;
- use a slightly darker neutral or blue-gray background behind blocks for depth;
- avoid returning to dark theme unless explicitly requested;
- avoid decorative gradients as the main background;
- use borders and subtle separation instead of heavy shadows.

Good pattern:

- page background: soft blue-gray/off-white;
- cards: white;
- borders: light blue-gray;
- values: strong navy/green/red/orange;
- headers: white or very light blue-gray.

### KPI blocks

For small KPI blocks such as Loss/Latency, RSSI, Delta, Uptime, Temperature:

- avoid nested cards with a second border inside the panel;
- label + value should sit directly in the block;
- values should be large and bold enough for operators;
- keep label uppercase or semi-uppercase when the dashboard uses operational language;
- prevent text clipping with DOM checks for `scrollWidth > clientWidth` and `scrollHeight > clientHeight`.

### Quality/status panels

For panels such as `Qualidade RF`, `RF Quality`, alarms, or health summary:

- do not use tiny chip text;
- make the section title prominent;
- labels should be readable at a glance;
- values should be larger than labels;
- keep grid rhythm consistent and avoid excessive empty space;
- avoid AI-looking status decoration by default: do not add `OK` / `INFO` / `ALERTA` tags to every metric and do not add colored side borders unless the user explicitly asks for that style;
- if counters can increment or indicate faults, prefer restrained operational triggers:
  - stronger value color only when abnormal;
  - neutral tile borders for normal state;
  - a small explicit warning only for actual non-zero/error conditions;
- if the user says colored borders/tags look like AI, remove them and keep a clean neutral metric grid.

### Tables and problem panels

When a switch table and active-problems/history panel sit side by side:

- make the two panels visually balanced, usually 50/50 width;
- keep problem rows readable with enough line height;
- avoid squeezing the problem panel into a narrow column if the table is wide;
- maintain equal top alignment and consistent panel heights where possible;
- if the problem panel already has the correct outer size, do not keep changing its height; fix the internal alert-card layout instead;
- if the problem panel is extended to match the table height, ensure the alert cards themselves also adapt: full width, normal wrapping, no truncation, no `overflow:hidden` that cuts long interface names;
- long problem rows should use full internal width, clear line-height, block-level timestamps, and wrapping for interface names without clipping;
- validate both panel dimensions and child alert overflow in the DOM, not just by screenshot.

### Icons

If FontAwesome or icon fonts render as squares/tofu in a tunnel/browser:

- hide broken icon glyphs for that view;
- use simple CSS fallback glyphs only for critical controls like back, fullscreen, refresh;
- do not leave empty buttons.

## Verification Snippets

Use browser console checks after rendering real data:

```js
(() => {
  const issues = [];
  document.querySelectorAll('h1,.tag,.title,.panel,.mini,.rf-box,.chan,.nav a,.stamp,button,input,td,th,.chip').forEach(el => {
    if (el.scrollWidth > el.clientWidth + 3 || el.scrollHeight > el.clientHeight + 4) {
      issues.push({
        text: (el.innerText || el.value || el.getAttribute('aria-label') || '').slice(0, 80),
        cls: el.className,
        sw: el.scrollWidth, cw: el.clientWidth,
        sh: el.scrollHeight, ch: el.clientHeight
      });
    }
  });
  return { issueCount: issues.length, issues: issues.slice(0, 10) };
})()
```

For balanced side-by-side panels:

```js
(() => {
  const sw = document.querySelector('.sw');
  const prob = document.querySelector('.prob');
  return {
    swW: sw?.getBoundingClientRect().width,
    probW: prob?.getBoundingClientRect().width,
    diff: sw && prob ? Math.round(sw.getBoundingClientRect().width - prob.getBoundingClientRect().width) : null
  };
})()
```

## Pitfalls

- Do not equate "professional" with dark mode. Respect the user's requested theme.
- Do not leave card-inside-card borders in compact KPI blocks.
- Do not make RF/quality labels too small; operators need to read them quickly.
- Do not let a Problems panel become narrower than its neighboring Switch table unless the layout intentionally prioritizes the table.
- Do not finalize from code only. Always view the dashboard with real data in the browser.

## References

- `references/cbmtech-troubleshooting-refinement-2026-07.md` — concrete refinements from a troubleshooting dashboard session: light theme, soft backdrop, KPI inner-border removal, RF Quality sizing, and equal-width Switch/Problems panels.
- `references/troubleshooting-dashboard-refinements.md` — condensed patterns for centered KPI blocks, non-truncating alert cards, equal-height problem panels, and OK/INFO/ALERTA quality triggers.
- `references/troubleshooting-dashboard-visual-corrections.md` — corrected guidance after user feedback: avoid AI-looking RF Quality tags/colored borders by default, preserve correct Problems panel size, and fix alert-card wrapping internally.
