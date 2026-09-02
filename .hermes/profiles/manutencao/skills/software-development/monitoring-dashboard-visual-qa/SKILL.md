---
name: monitoring-dashboard-visual-qa
description: Use when redesigning, iterating, or verifying operational monitoring/NOC dashboards so they look professional, compact, and not AI-generated. Covers light/dark dashboard visual rules, browser QA, deployment markers, and telecom-style monitoring pages.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, dashboard, monitoring, noc, visual-qa, anti-ai-slop]
    related_skills: [frontend-profissional-anti-ia, frontend-browser-qa, monitoring-dashboard-iteration]
---

# Monitoring Dashboard Visual QA

## Overview

Use this skill when changing operational dashboards: NOC, telecom, troubleshooting, Zabbix-backed dashboards, equipment folders, and per-equipment detail screens.

Goal: make the interface look professional and operational, not like an AI-generated template, while preserving the live data, routes, APIs, filters, and controls.

## Design Read

Read these screens as:

`Operational monitoring dashboard for technicians/NOC operators, compact and high-contrast, optimized for fast diagnosis and visually verified on real data.`

Do not treat them like landing pages. Avoid hero effects, decorative gradients, generic cards, and empty marketing-style polish.

## User Preference Rules

- Prefer compact, visibly verified dashboards with minimal filler.
- For light dashboards, keep cards/blocks white but use a subtly darker gray-blue background behind them for separation.
- Use full dark themes only when the user explicitly asks for dark.
- If the user asks for “cor branca mesmo”, interpret as light/white cards and panels, not a dark UI.
- If the user later asks for “leve escurecida atrás dos blocos”, darken the canvas/background, not the cards themselves.
- Validate visual changes in the browser before claiming completion.

## Anti-AI Visual Rules

Remove or avoid:

- Purple/blue generic gradients.
- Glow effects and heavy drop shadows.
- Excessive rounded cards.
- Decorative pills/dots/badges that do not help operations.
- Overly large headers.
- Generic template symmetry and empty spacing.
- Broken icon-font square glyphs.
- Light text on light backgrounds.

Prefer:

- Off-white or light gray-blue canvas.
- White cards with subtle borders.
- One strong operational blue accent.
- Strong dark text for labels and values.
- Compact tables/cards.
- Status colors only where they encode state.
- Small shadows only if they improve separation.

## Implementation Pattern

1. Locate templates and routes first.
2. Open and visually inspect the existing dashboard the user names as the reference before styling the new one. It is the source of truth for operational density, not generic design inspiration.
3. Copy or patch templates safely.
4. Add a unique CSS marker for every deployed visual revision.
5. Preserve existing data fetches, APIs, controls, filters, and navigation.
6. Use CSS overrides when a dashboard has existing inline or accumulated style blocks.
7. If removing data blocks, recompact the layout so no holes remain.
8. If icon fonts render as boxes, hide decorative `<i>` glyphs and add pseudo-element/text fallbacks for functional controls.

### Matching the size of existing dashboards

When the user requests that a dashboard use “o tamanho das outras”, do not enlarge it simply to improve readability or make every block fit one viewport. Match the named reference at the same desktop viewport:

- compare header height, page padding, grid gap, card minimum height, label/value font sizes, and table row height;
- retain compact NOC density; scrolling is preferable to oversized cards when that is how the reference works;
- avoid oversized hero panels, KPIs, and status cards unless the reference itself uses that scale;
- after any scale change, browser-QA the reference and the new page side by side, then check both DOM overflow and visual weight.

## Verification Checklist

After deployment:

- Restart or reload the service/container.
- Verify service health.
- Verify the page route returns 200 after login.
- Verify the data API returns 200 and non-empty data.
- Verify the CSS marker is present in served HTML.
- Check logs for traceback, exception, template/Jinja errors, and 500s.
- Open the screen in the browser with real rendered data.
- Check screenshots for:
  - cut-off text;
  - overlap;
  - weak contrast;
  - empty buttons;
  - broken/square icons;
  - layout holes;
  - too much filler space;
  - inconsistent controls.
- Run a DOM overflow probe for key labels/values when possible, but still inspect visually because contrast issues are not caught by overflow checks.

## Reporting Back

Final response should be short and operational:

- files changed;
- routes checked;
- APIs checked;
- health/log status;
- browser QA result;
- marker names if useful.

Do not just describe the design. Report what was actually deployed and verified.
