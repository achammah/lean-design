---
name: lean-design
description: Use when designing or building any UI screen, page, app view or component (HTML, CSS, React, Vue, Svelte, mockups, dashboards, forms, tables). Picks and writes the look first, reads the fitting Lean Design rule files before drawing, then checks the page against them and writes a <page>.rules.md.
---

# Lean Design

The rules sit in the `rules/` folder beside this file. They hold in any style: bold, quiet, dark or playful. Your look picks the rest.

## 0. Pick the look, before you read or draw

Write a design record beside the page, `<page>.design.md`:
1. The look in 2 or 3 concrete words (for example "deep navy, soft glass, playful").
2. The value of each style setting the look uses. The settings are listed in `aesthetic-usability-and-craft.md`, rule CRAFT-11, section "Style settings." (for example glow, gradient, frosted glass, colour field, accent count, density, corner radius, motion amount). Each setting has a default; a value other than the default applies only when this record names it.
3. Where the person gave a brand, a look or a reference, their words, quoted exactly.

An effect the record does not pick stays off. A page with no record is checked against every default, and the defaults are quiet: pick a look so the page has one.

## 1. Read, before the first line of the page

Read every file of the first row. Add the file or files of each other row the screen matches. A screen usually matches 2 to 4 rows.

Read each file whole, with your file reader. Do not skim, do not search for a few rules. If your context is compacted, the read is void: read again.
A file read for one screen covers the next screen of the same kind in the same round.

| The screen holds | Read (in `rules/`) |
|---|---|
| every screen | `hierarchy-and-focal-order.md`, `color-and-shade-systems.md`, `typography-systems.md`, `spacing-systems.md`, `gestalt-grouping.md`, `layout-balance-composition.md`, `depth-shadow-light.md`, `aesthetic-usability-and-craft.md`, `accessibility-and-semantics.md`, `machine-made-marks.md` |
| a list or a table of records | `tables-and-lists.md`, `density-and-progressive-disclosure.md` |
| figures, money, a chart or a meter | `data-and-money-legibility.md` |
| buttons, menus, row actions | `action-model-and-affordances.md` |
| a form, a setting, an edit | `forms-and-controls.md`, `errors-reversibility-undo.md` |
| a menu of screens, tabs, a path back | `navigation-and-orientation.md`, `cross-surface-consistency.md` |
| a dialog, a popover, a sheet | `dialogs-popovers-overlays.md` |
| an empty, first-run or no-result state | `empty-states-and-onboarding.md` |
| a status, a loading state, motion | `feedback-status-motion.md` |
| words a person reads: labels, messages, headings | `copy-and-language.md` |
| more than one language, or a script other than Latin | `language-and-locale.md` |
| a landing, marketing or showcase page | `showcase-pages.md` |

Not drawing files: `DESIGN-PRINCIPLES.md` (the index), `COMPLETENESS.md` and `CROPS.md` (for critics), `review-method-and-calibration.md`, `performance-and-speed.md`. Read them only when asked to review or to tune speed.

## 2. Check, before the person opens the page

Each rule has an **Objective test** and a ladder of rungs. Rung 5 is the THRESHOLD. A rule reads against the value your design record picked, where it has a setting.

1. If the measuring check is installed (`tools/measure/` of the Lean Design repository), run it on the page first. Its figures are facts: a failure it reports is a fault unless `<page>.design.json` lists that check under "exceptions" with the person's words (see `tools/measure/README.md`).
2. For every rule of every file you read, walk its Objective test on the page. Measure, do not guess: count the text sizes, list the colours, read the spacing values.
3. A rule below its THRESHOLD rung is a fault. Fix the page, then walk that test again.
4. A rule with nothing on this screen is not on this screen.
5. Write one line per rule into a file beside the page, `<page>.rules.md` (for `index.html`, `index.rules.md`). The rule id, then one of:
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

Say how many rules you checked, and how many were met, fixed, not on this screen and the person's word. Name the `<page>.design.md` and `<page>.rules.md` files. Do not state a verdict on the quality of the page: the count is the report.
If a rule file is missing, say so and name it. Do not make up its rules.
