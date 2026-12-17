# Spacing Systems

Whitespace as structure. Pillars: 1, 4.

---

### SPACE-1 — Start with too much whitespace, then remove
**Rule.** Give elements more room than feels necessary, then pull back; the habitual inverse (add margin until it stops looking bad) yields only the minimum room needed to not look broken. Deliberately dense views are a conscious exception, never a fallback.
**Grounding.**
- Refactoring UI, p.67 Mechanism: the add-until-ok habit optimizes for "not broken," never for great — the stopping condition itself is wrong.
- Refactoring UI, p.69 Mechanism: per-element judgment systematically underestimates the spacing the whole composition needs.
- Sanctioned exception: a hockey "Game Summary" dashboard deliberately keeps stats and box-score rows tightly packed because info-density is the explicit goal there (p.69) — density by stated intent, not by drift.
**Objective test.** The book's own diagnostic: reduce a panel's padding 20–30% — no visible harm = it was never generously spaced. Inverse probe: DOUBLE the current padding — if the doubled version still looks acceptable rather than absurdly empty, the original was under-spaced. Density is set before any value `[derived]`: from how often the screen is used, how heavy its decisions are and the visitor's mode. Three bands: spacious 24 to 96px, standard 16 to 64px, dense 8 to 32px. A working screen takes the standard band by default; the spacious band is for pages; a tool that is used all day on many rows may take the dense band. A dense tool states its band: that statement is the intent this principle asks of a tight view. A stated dense view is not probed by doubling `[derived]`: it is judged by the band it states, and the rungs below read their probes on the views that state no dense band. The bands size the gaps and paddings of regions and cards; the gap between two controls (SPACE-2) and the inner padding of a control or a table cell (TABLE-1) keep the values of their own rules. Density is a style setting of the design record `[derived]`, and standard is the default. A container outside the table of the picked band = flag. Standard: a side or compact panel pads 16px, a card 20 to 24px, and the page edge 24 to 32px. Sections stand 32 to 64px apart. Navigation rows are 32 to 36px tall and 4px apart; table rows keep TABLE-1. A side bar is 240 to 280px wide and a top bar 56 to 64px tall. Spacious, for showcase pages: sections stand 80 to 128px apart, one of the two gaps that may pass the spacious band; the other is the gap between the navigation and the hero headline, set below. A card pads 28 to 32px, or 24px on a phone. A heading stands 48px above its content, 32px on a phone. The navigation stands 96 to 128px above the hero headline, 48 to 64px on a phone. Dense: the dense band above.
**✗ WRONG.** A "50 customer reviews" card gives its rating bars, headline, and "Write a review" button only the minimum padding needed to avoid touching the card's edge — every element sits at the bare edge of "not broken."
**✓ RIGHT.** The identical card, same content, same colors — just substantially more internal padding around the rating list and more gap before the CTA section — reads as calmer and more premium with zero content change. (A stats dashboard stays tight by stated intent.)
**Crop.** RU-17 (p.66–69 — tight/loose reviews-card pair; the deliberately-dense dashboard exception).
**Score — grounded ladder (0→10).**
- **0** — ≥2 regions where content sits at bare "just not touching" distance (<8px) from its container edge — the add-until-not-broken stopping condition everywhere *(source: Refactoring UI p.67 — ✗ review card)*.
- **2** — ≤1 bare-edge region, but doubling the padding of all 3 sampled containers still looks acceptable — the whole surface is under-spaced by the book's own diagnostic *(source: Refactoring UI p.67 doubling diagnostic)*.
- **4** — doubling looks clearly over-empty on 1–2 of 3 sampled containers; the rest remain under-spaced *(source: Refactoring UI p.67–69)*.
- **5 — THRESHOLD:** doubling looks clearly over-empty on all 3 sampled containers AND a 20–30% padding reduction on a representative panel produces visible harm (grouping/calm degrades) — the originals were genuinely generous *(source: Refactoring UI p.67–69 — reduction + doubling probes)*.
- **6** — + zero content elements at bare-edge (<8px) distance anywhere on the surface *(source: Refactoring UI p.67)*.
- **7** — + every tightly-packed region is an explicit info-density context (dashboard/box score/data table); no density by drift *(source: Refactoring UI p.69 — hockey Game Summary exception, density by stated intent)*.
- **8** — + gaps before section boundaries/CTA blocks measurably larger than intra-section gaps — per-element generosity carried up to composition level *(source: Refactoring UI p.69; p.96–99 group-spacing floors)* `[derived: Refactoring UI pp.69+96–99]`.
- **10** — composition reads calmer/premium at a squint with zero content change vs a denser variant; every density exception is by stated intent, never as an excuse *(source: Refactoring UI p.66–69 — ✓ "50 customer reviews" card)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — RU#8: whitespace discipline is load-bearing across nearly every other principle's legibility.

### SPACE-2 — Non-linear scales for spacing, sizing, type
**Rule.** Use a constrained scale where adjacent steps differ ≥~25%, tight at the small end and geometric at the large end; hand-rounded values, never fractional modular-scale artifacts. The steps of a type scale are judged by TYPE-1 `[derived]`. Every spacing value sits on a 4px grid `[derived]`.
**Grounding.**
- Refactoring UI, p.71 Mechanism: perception is relative (p.71)
- Refactoring UI rule of thumb, p.72
- Refactoring UI on type: a modular ratio scale ends up with many sizes that fall between pixels and "you usually need more sizes" than a clean ratio provides (p.104) — hence hand-crafted rounded scales for interface work.
**Objective test.** For every adjacent scale pair compute (v₂−v₁)/v₁ ≥ ~25%. Type scale: its steps are judged by TYPE-1 `[derived]`; here every value a whole (non-fractional) pixel — any `.xxx`px value is an unrounded modular artifact. Screen audit: sample ≥10 padding/margin values — clustering on a small repeated set = designed; scattered ad hoc values = assembled (DI p.493 spacing-audit test). Every margin, padding, gap and fixed height is a multiple of 4px, from one scale that holds 4 and 12 `[derived]`. A sampled value off that grid = flag, except a nudge of 2px inside a control. An arbitrary value off the scale in the styles (`mt-[13px]`, an inline px value) = fail.
**✗ WRONG.** A hotel card with paddings of 26/24/12/15/21/25/13/22px — adjacent values like 24px/26px differ by under 10%, an imperceptible, wasted distinction; a 4:5-ratio type scale from a 16px base emitting 12.8, 25, 31.25, 39.06px. Paddings of 11, 13 and 18px; a scale of multiples of 8 only, with no 4 and no 12.
**✓ RIGHT.** A 16px-base spacing scale — 4, 8, 12, 16, 24, 32, 48, 64, 96, 128… — every step ≥25% (4→8 = 100%, 512→640 = 25%); a hand-set 12/14/16/18/20/24/30/36/48/60/72px type scale, every value a round pixel, steps widening as sizes grow. On an app screen at standard density `[derived]`: 8 as the main rhythm, 16px between cards, 24px inside a card, 12px between bordered controls, 24px between the visible glyphs of controls that have no border.
**Crop.** RU-03 (p.70–74 — arbitrary-pixel hotel card vs the 16px-multiple scale bar chart; p.99–107 — the 10-font-size listing card vs the hand-crafted 12–72px scale).
**Score — grounded ladder (0→10).**
- **0** — ≥3 adjacent scale pairs differ by under ~25% (imperceptible distinctions) AND ≥2 fractional-px (`.xxx`px) values in use *(source: Refactoring UI p.71–72 — "no two values... closer than about 25%"; p.104 — "31.25px, 39.063px, 48.828px" modular artifacts)*.
- **2** — 1–2 adjacent pairs under 25%, or values scattered ad hoc with no repeated set *(source: Refactoring UI p.72; Designing Interfaces p.493 spacing-audit test)*.
- **4** — all in-use pairs ≥~25%, but 1 fractional-px value remains or the sampled values cluster imperfectly *(source: Refactoring UI p.71–72)*.
- **5 — THRESHOLD:** all adjacent in-use pairs ≥~25% AND zero fractional-px values AND ≥10 sampled padding/margin values cluster on a small repeated set (≤8 distinct) *(source: Refactoring UI p.72, p.104; Designing Interfaces p.493)*.
- **6** — + no improvised off-scale value observed anywhere (the scale has enough steps for real usage) *(source: Refactoring UI p.104 — "you usually need more sizes")*.
- **8** — + steps are non-linear: tight at the small end, absolute increments widening at the large end (e.g. 4→8 vs 96→128) *(source: Refactoring UI p.71 — the 33%-vs-4% relative-perception mechanism)*.
- **10** — full hand-rounded geometric scale matching the book's ✓ example — every spacing step ≥25%, every value a round pixel, progression widens with size *(source: Refactoring UI p.70–74, p.99–107 — 16px-multiple spacing bar chart + 12–72px type scale)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — RU#9: a foundational system decision governing consistency across the entire product (DI#33's spacing-audit umbrella concurs, high).

### SPACE-3 — Make nearly-identical values exactly identical
**Rule.** If two spacings/sizes/colors are almost the same, make them the same; every difference must have an articulable reason or be removed.
**Grounding.**
- About Face, Ch17, p.423
- Mechanism: near-identical-but-not-identical values read to the eye as unintentional sloppiness even when each instance looks acceptable in isolation — the mismatch itself signals "not designed," independent of the individual values.
**Objective test.** Measure every value serving one functional purpose on a screen (all section gaps, all body text sizes): count distinct values within 20% of each other that are not byte-for-byte identical — target 0 near-duplicates; differences are either exact or categorically distinct (16 vs 32, not 16 vs 15). The opposite pole `[derived]`: one spacing value used for every gap on a screen gives every element equal weight = flag (SPACE-4 needs at least two steps). Corner radii follow the same discipline: one small scale; a box inside a padded box takes outer radius = inner radius + padding + the width of any border (past 24px of padding each layer keeps its own radius `[derived]`), and up to that padding a padded parent and its child never share one radius. The icon side of a control takes about 2px less padding than its text side, so that the two sides look equal (an optical correction inside one control, not a near-duplicate pair). A nested radius is never under 4px unless it is zero by design `[derived]`. Compute each one: a radius under that and not zero = flag.
**✗ WRONG.** Card A has 16px internal padding, Card B (same component, different screen) has 15px, Card C has 18px — each hand-tuned in isolation, none of the differences serving any purpose. A 2px chip inside a 12px card with 10px padding.
**✓ RIGHT.** One padding token (16px) everywhere the card pattern appears; a card that genuinely needs more room (e.g. one containing a chart) takes a distinctly different token (32px), not an incidental nudge. A 4px chip in that card, or a square one by design.
**Crop.** none (measurement discipline, not a rendered example).
**Score — grounded ladder (0→10).**
- **0** — ≥2 near-duplicate pairs (values within 20% of each other, not byte-identical) serving the same functional purpose AND ≥2 deviating instances of the same component pattern *(source: About Face Ch17, p.423)*.
- **2** — exactly 1 near-duplicate pair, or exactly 1 deviating instance of an otherwise-reused pattern *(source: About Face p.423)*.
- **4** — 0 near-duplicate pairs, but some remaining differences are not yet categorically distinct (e.g. 16 vs 20, not clearly a different token) *(source: About Face p.423)*.
- **5 — THRESHOLD:** 0 near-duplicate pairs measured AND the same component pattern uses a byte-identical value everywhere it appears *(source: About Face p.423 — "make that spacing exactly the same")*.
- **7** — + every intentional difference is categorically distinct (16 vs 32, a different token — never an incidental nudge like 16 vs 15/18) *(source: About Face p.423)*.
- **10** — + every surviving distinct value maps to an identifiable functional reason (e.g. a chart-bearing card takes a distinctly different token than a plain card), matching the book's ✓ example *(source: About Face p.423)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — AF#2: a hygiene/craft signal that compounds visual-noise perception but rarely blocks task completion alone.

### SPACE-4 — Space within a group < space between groups
**Rule.** With no border/background separating groups, equal spacing above and below an element makes its membership ambiguous; intra-group space must be strictly smaller than inter-group space — labels/inputs, list items, headings, icon rows alike. A heading takes more space above it than below it, and each level of nesting takes one step of indent `[derived]`.
**Grounding.**
- Refactoring UI, p.99 Its fixes: 20px between / 10px within a label-field pair (2:1); 6px icon-to-count / 36px to the next group (6:1); 36px between bullets / 24px within (1.5:1, the floor of the grouping) (pp.96–99).
- Counted `[derived]`: on 442 of 530 whole screens the distance between two subjects is at least the distance inside one; on 284 of 530 it is half as much again or more.
- Designing Interfaces, p.218 — the same floor from Gestalt: intra-group gap strictly smaller, a ≥2× ratio defensible (label-to-field 4px, group-to-group ≥24px).
- Universal Principles: proximity is among the strongest ways to show relatedness and generally beats competing cues such as similarity. (p.196) Mechanism: get spacing wrong and the misparse wins regardless of styling — a lack of proximity produces "the perception of multiple, disparate chunks."
**Objective test.** Measure gap-above vs gap-within any spacing-grouped pair: within < between strictly, target ~2:1; equal gaps (20px/20px) fail. The two numbers of the library relate so `[derived]`: under 1.5 times the grouping itself fails (GEST-1, GEST-5, GEST-6, DENS-2, NAV-3); this rule passes at 2:1, and an app screen is written at that ratio. Label-to-referent distance < label-to-any-unrelated-element distance. Where a group cannot take that gap, a hairline carries the grouping; a line is never doubled by a large gap `[derived]`.
**✗ WRONG.** A billing form gives 20px above AND below "Street address" — the label floats equidistant between two fields, ambiguous which it names; list bullets spaced exactly at the wrapped-line height, so item boundaries vanish.
**✓ RIGHT.** 20px above the label, 10px to its own input; 6px icon-to-count, 36px to the next icon group.
**Crop.** RU-05 (p.96–99 — form/list/icon-row triad), UP-03 (p.197 — the Big Bend Trail sign misread vs corrected grouping).
**Score — grounded ladder (0→10).**
- **0** — ≥2 spacing-grouped pairs (label/field, list items, heading/paragraph, icon/count) with equal or inverted gap-within vs gap-between *(source: Refactoring UI p.99; Designing Interfaces p.218; Universal Principles p.196)*.
- **2** — exactly 1 equal/inverted pair, or any measured group's between:within ratio under 1.5:1 (visually ambiguous) *(source: Refactoring UI p.96–99)*.
- **4** — within < between strictly on every group, but the ratio is under 2:1 on at least one *(source: Refactoring UI p.96–99 — its own fixes run ~2:1)*.
- **5 — THRESHOLD:** within < between strictly on every measured group AND the ratio is ≥2:1 everywhere *(source: Refactoring UI p.96–99 — 20px/10px label-field, 36px/6px icon groups)*.
- **7** — + every label is measurably closer to its own referent than to any unrelated element *(source: Universal Principles p.196)*.
- **10** — + inter-item gap exceeds the intra-item wrapped-line gap in every list, so boundaries never vanish *(source: Universal Principles p.197 — Big Bend Trail sign misread vs corrected grouping; Refactoring UI p.96–99)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — majority: DI#7 high (foundational for any control-dense screen) + UP-Proximity high, vs RU#13 med (noted: RU treats it as a narrow micro-pattern).

### SPACE-5 — Whitespace is the grouping mechanism, not decoration
**Rule.** Proximity/whitespace signals structure before any label is read; use space first, and where repositioning is impossible, a shared container corrects the grouping (see GEST-3).
**Grounding.**
- Designing Interfaces, p.218. Mechanism: grouping is perceived pre-attentively from position alone — structure is read before a single label is.
- Universal Principles guideline, p.196 Mechanism: grouping via proximity makes related elements read as related.
- Universal Principles (Uniform Connectedness), p.246 — the sanctioned fallback when elements cannot be repositioned.
**Objective test.** For each control: its nearest neighbor by measured distance must be its own label/group. Any control equidistant-or-closer to an unrelated element = misgrouping. Direct labels on data displays; a legend forcing back-and-forth lookup fails where direct labeling fits.
**✗ WRONG.** A form field whose label sits 20px above it while the next question's label sits only 16px below — the field visually reads as belonging to the wrong label.
**✓ RIGHT.** Label-to-field 4–8px; group-to-group ≥24px; the grouping legible at a squint, before any text is read.
**Crop.** DI-07 (Fig. 4-12, p.218 — grouped controls vs isolated groups outlined in red).
**Score — grounded ladder (0→10).**
- **0** — ≥2 controls whose nearest neighbor by measured distance is NOT their own label/group *(source: Designing Interfaces p.218)*.
- **2** — exactly 1 misgrouped control, or group boundaries merge/misparse when the surface is blurred *(source: Designing Interfaces p.218)*.
- **4** — every control's nearest neighbor is its own group, but squint legibility still fails (boundaries not perceptible from position alone) *(source: Designing Interfaces Fig.4-12, p.218)*.
- **5 — THRESHOLD:** every control's nearest neighbor is its own label/group AND group boundaries are perceptible from position alone under blur, before any text is read *(source: Designing Interfaces p.218; Universal Principles p.196 — grouping "reduces complexity... reinforces relatedness")*.
- **7** — + data displays use direct labels wherever they fit, with no forced legend/key lookup *(source: Universal Principles p.196)*.
- **10** — + every set that cannot be repositioned is corrected via a shared container/background, so no misgrouped set is left with neither proximity nor a common region *(source: Universal Principles p.246 — Uniform Connectedness)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — DI#7 high + UP-Proximity high (proximity "will generally overwhelm competing visual cues"); no dissent.

### SPACE-6 — Interactive targets: size and separation floors
**Rule.** Targets meet and exceed the ~44px class floor on BOTH axes (the hit area, not the glyph); adjacent interactive elements get ≥8px separation, and opposite-intent pairs (accept/deny, save/delete) get ≥16px or a distinct grouping. On a desktop screen driven by a pointer the size floor is 32px, and no target is ever under 24px `[derived]`.
**Grounding.**
- Laws of UX (Fitts), p.15 And, p.18 — size damages FELT usability even at zero errors. Published minimums (Table 2-1, p.18: Apple 44×44pt, Material 48×48dp, WCAG 44px, NN/g 1×1cm) are floors, p.18.
- Laws of UX on separation, p.19, so overlap onto neighbors is inevitable; Google's guidance quoted, p.19. The book's own failure case is LinkedIn's accept/deny sitting so close together that picking one without hitting the other takes real effort (p.21); Apple CarPlay's "ample space between interactive elements" is the fix (p.22).
- About Face, Ch17, p.423 Mechanism: crowding is a functional defect — it raises error rate and cognitive load, not merely "looks bad."
**Objective test.** Scripted: `getBoundingClientRect()` width AND height ≥44 for every interactive node (`<button>`/`<a>`/`role="button"`/checkbox); either axis failing = fail. Edge-gap (not center distance) between adjacent interactive bounding boxes ≥8px; destructive-vs-benign adjacent pairs ≥16px OR different row/zone + different visual treatment. Per screen, count control pairs whose hit areas nearly touch or whose boundaries lack a consistent gutter — target 0. Pointer reading `[derived]`: on a desktop screen driven by a mouse the size floor is 32px on both axes (never under 24px); 44px stays the floor wherever touch is possible. The rungs below read "the 44px floor" with this reading.
**✗ WRONG.** A 20×20px delete icon that IS the tap target inside a 44px row; ✕/✓ circles 4px apart, same size and fill, on a mobile request card.
**✓ RIGHT.** The 20px glyph inside a 44×44 transparent hit area; accept as a filled primary, deny as a ghost button at the opposite side, 8dp+ of edge gap — spacing AND contrast both signal "don't chain-tap."
**Crop.** LU-02 (Fig. 2-2/Table 2-1, pp.18–20 — touch-accuracy heat map + minimums table), LU-03 (Fig. 2-5 vs 2-6, p.22 — LinkedIn cramped vs CarPlay spaced).
**Score — grounded ladder (0→10).**
- **0** — any primary/frequent action's hit area fails the ≥44px floor on either axis (`getBoundingClientRect()`), or ≥3 interactive nodes fail *(source: Laws of UX p.18 — Table 2-1, Apple 44×44pt/Material 48×48dp/WCAG 44px floors)*.
- **2** — 1–2 non-primary, edge-case controls fail the 44px floor, or ≥2 adjacent interactive pairs have closest-edge gap under 8px *(source: Laws of UX p.18–19)*.
- **4** — all interactive nodes pass the 44px floor on both axes, but a small glyph (<44px) IS the tap target somewhere *(source: Laws of UX p.18)*.
- **5 — THRESHOLD:** all interactive nodes measure ≥44px on both axes (≥32px with a pointer on a desktop, never under 24px `[derived: the pointer reading]`) AND every adjacent-pair edge gap is ≥8px *(source: Laws of UX p.18 floor table; p.19 — Google's)*.
- **7** — + every destructive/irreversible-vs-benign adjacent pair has ≥16px edge gap OR sits in a different row/zone with distinct visual treatment *(source: Laws of UX p.21–22 — LinkedIn accept/deny cramped-failure vs Apple CarPlay "ample space" fix)*.
- **8** — + every small glyph is wrapped in an invisible padded hit area rather than being the tap target itself *(source: Laws of UX p.18–19 — fingertip/target-size mechanism)*.
- **10** — + high-frequency or error-costly actions (primary CTA, submit, delete) measure visibly above the floor, ≥48px on both axes *(source: Laws of UX p.18)*.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — LU#2 high (undersized targets damage felt usability even at zero errors) + LU#3 high (mis-taps on opposite-intent actions are high-cost) + AF#6 high (crowding ties directly to error rate); unanimous.

### SPACE-7 — Edges and insets have floors [derived]
**Rule.** Text sits at least 8px inside its container and 16px from the window edge, and the two side margins of a page match `[derived]`.
**Grounding.** Derived: no book states the numbers; impeccable and taste-skill state them. SPACE-1 entails the floor: content at a bare edge is the add-until-not-broken stopping point.
**Objective test.** (a) Text to the edge of a bordered or filled container: under 8px = fail; 12 to 16px is the target. (b) Body text to the window edge: under 16px = fail, or under 12px on a window 480px wide or less. (c) Left and right content margins differ by at most 1px at each of the widths 1440, 1024, 768 and 390px. (d) Cards in a sideways scroller keep the same inset at both ends.
**✗ WRONG.** A chip whose text touches its border; body text 8px from a phone edge.
**✓ RIGHT.** Text 12px inside its chip; 16px side margins on the phone, equal on both sides.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** Text touches the edge of its container, or body text runs past the window-edge floor, on more than one element `[derived]`.
- **3** one text inset or one window edge under its floor, or side margins that differ at one checked width `[derived]`.
- **5 — THRESHOLD:** every text inset holds 8px, every window edge holds its floor, and both side margins match at every checked width `[derived]`.
- **7** + text insets sit at 12 to 16px, and every sideways scroller keeps the same inset at both ends `[derived]`.
- **10 — ✓** Every inset on the target and every margin equal, at every width; nothing reads as squeezed against an edge `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived principle; text at an edge reads as broken in every style, but it rarely blocks a task alone.
