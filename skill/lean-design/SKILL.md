---
name: lean-design
description: Use when designing or building any UI screen, page, app view or component (HTML, CSS, React, Vue, Svelte, mockups, dashboards, forms, tables). Reads the fitting Lean Design rule files before drawing, then checks the page against them and writes a <page>.rules.md.
---

# Lean Design

One accent. Nothing extra.

The rules sit in the `rules/` folder beside this file. Read them before you draw. Check the page against them before you show it.

## 1. Read, before the first line of the page

Read every file of the first row. Add the file or files of each other row the screen matches. A screen usually matches 2 to 4 rows.

Read each file whole, with your file reader. Do not skim, do not search for a few rules. If your context is compacted, the read is void: read again.
A file read for one screen covers the next screen of the same kind in the same round.

| The screen holds | Read (in `rules/`) |
|---|---|
| every screen | `hierarchy-and-focal-order.md`, `color-and-shade-systems.md`, `typography-systems.md`, `spacing-systems.md`, `gestalt-grouping.md`, `layout-balance-composition.md`, `depth-shadow-light.md`, `aesthetic-usability-and-craft.md` |
| a list or a table of records | `tables-and-lists.md`, `density-and-progressive-disclosure.md` |
| figures, money, a chart or a meter | `data-and-money-legibility.md` |
| buttons, menus, row actions | `action-model-and-affordances.md` |
| a form, a setting, an edit | `forms-and-controls.md`, `errors-reversibility-undo.md` |
| a menu of screens, tabs, a path back | `navigation-and-orientation.md`, `cross-surface-consistency.md` |
| a dialog, a popover, a sheet | `dialogs-popovers-overlays.md` |
| an empty, first-run or no-result state | `empty-states-and-onboarding.md` |
| a status, a loading state, motion | `feedback-status-motion.md` |
| words a person reads: labels, messages, headings | `copy-and-language.md` |

Not drawing files: `DESIGN-PRINCIPLES.md` (the index), `COMPLETENESS.md` and `CROPS.md` (for critics), `review-method-and-calibration.md`, `performance-and-speed.md`. Read them only when asked to review or to tune speed.

## 2. Check, before the person opens the page

Each rule has an **Objective test** and a ladder of rungs. Rung 5 is the THRESHOLD.

1. For every rule of every file you read, walk its Objective test on the page. Measure, do not guess: count the text sizes, list the colours, read the spacing values.
2. A rule below its THRESHOLD rung is a fault. Fix the page, then walk that test again.
3. A rule with nothing on this screen is not on this screen.
4. Write one line per rule into a file beside the page, `<page>.rules.md` (for `index.html`, `index.rules.md`). The rule id, then one of:
   - `met`
   - `fixed: <what changed>`
   - `not on this screen`
   - `person's word: "<their words>"`

Example:

```
SPACE-3 met
SPACE-4 fixed: card padding 14px and 16px made 16px; gap between groups now 32px
TABLE-7 not on this screen
COLOR-2 person's word: "keep the red header, it is our brand"
```

## 3. The person's own word wins

When the person's pick, their brand or their own words ask for what a rule refuses, their word stands. Do not change it. Write the line as `person's word:` with their words quoted exactly.
Never invent a quote. If you are unsure they asked for it, it is a fault: fix it.

## 4. Report

Say how many rules you checked, and how many were met, fixed, not on this screen and the person's word. Name the `<page>.rules.md` file. Do not state a verdict on the quality of the page: the count is the report.
If a rule file is missing, say so and name it. Do not make up its rules.
