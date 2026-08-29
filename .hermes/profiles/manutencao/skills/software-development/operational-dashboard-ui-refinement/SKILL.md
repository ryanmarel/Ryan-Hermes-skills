---
name: operational-dashboard-ui-refinement
description: Use when refining dense operational/NOC/telecom dashboards after user visual feedback. Focuses on preserving approved layout dimensions, improving internal information layout, avoiding AI-looking visual gimmicks, and verifying in-browser.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [frontend, dashboard, noc, monitoring, visual-qa, anti-ai-slop]
    related_skills: [frontend-profissional-anti-ia, monitoring-dashboard-iteration, visual-dashboard-iteration]
---

# Operational Dashboard UI Refinement

## Overview

Use this skill for iterative visual refinement of operational dashboards: NOC, telecom, Zabbix, RF, switch, troubleshooting, monitoring folders, and equipment panels. The goal is a compact, professional interface that operators can read quickly, without generic AI-generated visual styling.

This skill complements broader frontend anti-slop skills. It focuses on the high-risk details that show up during live dashboard polishing: block sizing, internal layout, alert lists, scroll areas, visual triggers, and screenshot-based validation.

## Design Read

Read these screens as: operational dashboard for technicians/operators, compact and evidence-first, with restrained visual hierarchy. Data legibility beats decoration.

Prefer:

- white or dark themes according to the user's latest request;
- strong text contrast;
- compact cards;
- clear grouping;
- minimal empty space;
- discrete status color only where it helps operation.

Avoid:

- decorative colored borders everywhere;
- tags/pills such as `OK`, `INFO`, `ALERTA` unless explicitly requested;
- glow, gradients, animated gimmicks;
- changing block sizes when the user only asked to fix content layout.

## Workflow

1. Identify the exact route/template/component.
2. Preserve existing data/API behavior.
3. Before changing layout, decide whether the user is criticizing:
   - the container size/position; or
   - the content arrangement inside the container.
4. If the user says a block size was correct, do not resize it. Adjust only internal layout.
5. Apply small CSS/JS overrides with a marker comment for verification.
6. Restart/reload the service if needed.
7. Verify:
   - HTTP route status;
   - API status;
   - server/container logs;
   - browser DOM overflow measurements;
   - visual screenshot.

## Block Size vs Internal Layout

When feedback says a block is bad, do not assume the container is wrong.

Examples:

- `o bloco estava no tamanho correto` means preserve width/height/grid placement.
- `era só corrigir a disposição das informações dentro do bloco` means adjust padding, line breaks, list layout, row structure, overflow, typography.
- If a list needs more capacity but the block size is approved, add internal scrolling to the list element, not to the whole page and not by increasing the panel height.

Recommended pattern:

```css
.panel.problems {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.panel.problems .problem-list {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
}
```

Verify with DOM:

- panel height equals the approved peer block height;
- inner list has `overflow-y: auto` or `scroll`;
- list `clientHeight` is smaller than or equal to panel available height;
- no alert item has `scrollWidth > clientWidth` unless horizontal scrolling is intended.

## Alert/Problem Panels

For `Problemas ativos`, alarms, events, or incident lists:

- keep host, status, message, and time as separate visual units;
- avoid long single-line strings that look cramped;
- let message text wrap naturally;
- keep status badge small and technical;
- use internal scroll when the block has a fixed/approved size;
- do not stretch the whole block just to fit more events.

Good internal structure:

```html
<li class="problem-row">
  <div class="problem-head">
    <span class="problem-pill">ATIVO</span>
    <span class="problem-host">SWITCH_CA_01</span>
  </div>
  <div class="problem-message">Interface gigabitethernet... Link down</div>
  <small class="problem-time">início 21/07/2026 15:23:48</small>
</li>
```

## Visual Triggers Without AI-Looking Decoration

For quality/error counters, RF metrics, loss, RSSI, delta, uptime, or alarms:

Use restraint. The user has corrected that colored side borders and status tags can look like AI/template UI.

Prefer:

- value color only for abnormal states;
- font weight/size hierarchy;
- subtle background tint only when necessary;
- clean labels and values;
- no decorative `OK/INFO/ALERTA` tags by default.

Only add explicit tags/badges if the user asks for them.

## KPI Blocks

For small KPI blocks like Loss, RSSI, Delta:

- remove accidental inner borders when the panel itself already has a border;
- center content if requested;
- keep label and value close enough to read as one unit;
- use tabular figures or strong numeric typography;
- verify no pseudo-elements or decorative sparks remain if the user complains about fine lines.

## Visual QA Checklist

After changes, capture and inspect the page.

Check:

- approved block sizes preserved;
- alert content not clipped;
- internal scroll present where expected;
- no decorative tags/borders that the user asked to remove;
- no text overlap/cutoff;
- no large dead space caused by a content fix;
- peer blocks align visually.

DOM probes to run when possible:

```js
const panel = document.querySelector('.panel.prob');
const list = document.querySelector('.panel.prob .problems');
({
  panelH: panel?.getBoundingClientRect().height,
  listOverflowY: getComputedStyle(list).overflowY,
  listClientHeight: list?.clientHeight,
  listScrollHeight: list?.scrollHeight,
});
```

Also inspect element overflow:

```js
[...document.querySelectorAll('.panel,.chip,.problem-row,li')]
  .filter(el => el.scrollWidth > el.clientWidth + 3 || el.scrollHeight > el.clientHeight + 4)
  .map(el => ({ text: el.innerText.slice(0, 80), cls: el.className }));
```

## References

- `references/troubleshooting-dashboard-refinement.md` — condensed lessons from an iterative telecom troubleshooting dashboard refinement, including fixed alert panels with internal scroll and clean RF quality blocks.

## Pitfalls

1. **Resizing when content layout was the issue.** Preserve the approved block size and fix the internals.
2. **Adding badges/tags that look like AI UI.** If the user asks for professional/clean, use subtle status semantics, not decorative tags.
3. **Hiding content by making the panel fixed-height.** Put scroll on the inner list.
4. **Trusting DOM overflow alone.** A block can be technically unclipped but still visually cramped; use screenshot QA.
5. **Changing multiple blocks at once without visual comparison.** Make one class of change, validate, then continue.
