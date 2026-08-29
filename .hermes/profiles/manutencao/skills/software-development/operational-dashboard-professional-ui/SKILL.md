---
name: operational-dashboard-professional-ui
description: Use when redesigning or refining operational monitoring/NOC dashboards so they look professional, compact, legible, and not AI-generated while preserving live data, routes, APIs, and actions.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, dashboard, monitoring, noc, visual-qa, anti-ai-slop]
    related_skills: [frontend-profissional-anti-ia, frontend-browser-qa, monitoring-dashboard-iteration]
---

# Operational Dashboard Professional UI

## Overview

Use this skill for production dashboards, NOC panels, troubleshooting screens, remote-operation maps, and equipment monitoring folders. The goal is not a flashy redesign. The goal is a professional operational interface: fast to read, compact, consistent, and visually verified with real data.

This skill extends general anti-AI frontend work with dashboard-specific rules learned from iterative monitoring dashboard refinements.

## When to Use

Use when the user asks to:

- Tirar “cara de IA” de dashboard de monitoramento.
- Make a monitoring/troubleshooting dashboard professional.
- Change dashboard theme while preserving live data.
- Refine cards, status bars, equipment grids, RF/telecom blocks, tables, or NOC controls.
- Apply the same visual standard across multiple operational dashboards.

## Core Rules

1. Preserve function first.
   - Keep existing routes, APIs, forms, auth, links, buttons, and polling behavior.
   - Prefer CSS/template overrides before touching backend or data logic.
   - Only alter JS when needed for rendering, labels, filtering, or removing requested metrics.

2. Follow the latest user theme correction.
   - If the user says “branco mesmo”, use a white/light professional theme.
   - Do not switch to dark because it looks more modern unless explicitly requested.
   - If the user asks dark background with black translucent blocks, apply exactly that and verify contrast.

3. Remove AI-looking visual tells.
   - No generic purple/blue gradients.
   - No glow, blur, huge shadows, decorative pills, or animated hover scale unless operationally useful.
   - No empty hero-like header on data dashboards.
   - No repeated generic card style without hierarchy.
   - No icons that render as tofu/squares.

4. Prioritize operational readability.
   - Compact cards.
   - Strong labels.
   - Tabular/legible numbers.
   - Clear status colors.
   - Minimal empty space.
   - No text truncation, overlap, or weak contrast.

## Theme Patterns

### White/light professional dashboard

Use this when the user asks for white/light:

- Body: off-white or light blue-gray background, not saturated gradient.
- Sections/cards: white panels with subtle border.
- Shadows: none or very subtle; avoid floating SaaS-card look.
- Header/filter bars: white or light blue-gray, with sober dark text.
- Text: dark navy/ink, not gray-on-gray.
- Status: green/blue ok, yellow/orange warning, red critical/offline.
- Tables: strong header contrast, clean row borders.

### Dark professional dashboard

Use this only when requested or already established:

- Body: solid dark navy/black-blue.
- Blocks: if requested, black translucent blocks around 20% opacity.
- Avoid purple/blue glow backgrounds.
- Keep labels light and values high contrast.
- Use color only for status and key values.

## Metric Removal / Layout Compaction

When the user asks to remove a class of metrics, such as fiber/radio powers:

1. Identify every visible label and unit variant.
   - Examples: POWER, TX/RX, dBm, RSL, RSSI, CH, radio chains, fiber labels.
2. Remove the data blocks from rendering or hide the relevant cells.
3. Compact the grid after removal.
4. Re-check for large empty holes.
5. Validate body text no longer contains the removed label/unit when appropriate.

Do not remove unrelated operational data unless the user explicitly asks.

## Status Bars and Base Names

For equipment/base name bars:

- Use semantic color directly.
- If user says the base bar should be blue when functioning, make functioning/online blue and offline red.
- Keep labels short and readable.
- Avoid gradients in status bars unless the existing design requires them.

## Icon Pitfall

Browser/tunnel environments may fail to render FontAwesome or icon fonts, leaving square glyphs or empty buttons. During QA:

- Inspect screenshots for square/tofu icons.
- If broken, hide the icon font glyphs for affected controls.
- Add simple fallback labels or Unicode characters for critical controls:
  - back: `‹`
  - fullscreen: `⛶`
  - refresh: `↻`
- Verify no button is visually empty.

## Verification Loop

Before declaring done:

1. Deploy or serve the real page.
2. Check health/container/process state when applicable.
3. Check page route HTTP status.
4. Check API route HTTP status and real row/equipment counts.
5. Add or confirm a version marker in the template/CSS so you know the served page is current.
6. Check logs for traceback/exception/Jinja/500 errors.
7. Open the page in a browser and visually inspect.
8. Use DOM overflow checks for important labels/values:
   - `scrollWidth > clientWidth`
   - `scrollHeight > clientHeight`
9. Fix issues and repeat until acceptable.

## Final Response

Keep the final report operational and concise:

- Files changed.
- Routes affected.
- What visual changes were made.
- Health/API/log validation results.
- QA visual result.
- Public/local URL if relevant.

Do not include credentials or secret tunnel details.

## Reference Files

- `references/cbmtech-dashboard-refinement.md` — concrete patterns from a multi-dashboard refinement session covering TW, Frentes, and troubleshooting dashboards.
