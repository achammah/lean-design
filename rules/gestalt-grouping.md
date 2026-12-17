# Gestalt Grouping

How the eye infers structure before reading a single word. Pillars: 2, 3, 4.

---

### GEST-1 — Proximity: closeness IS relatedness
**Rule.** Elements near each other read as related; proximity is among the strongest grouping cues and generally overwhelms competing signals; labels sit directly on/beside what they describe.
**Grounding.**
- Universal Principles (p.196). Guideline: keep labels and supporting information next to what they describe, and label graphs directly instead of with legends. Mechanism: grouping via proximity makes related elements read as related. — the trail-sign misparse (destination words split so they pair with the wrong neighbor) is the canonical failure (p.197).
- Designing Interfaces (p.218). Mechanism: spatial distance is parsed as semantic distance before any label is read.
- Refactoring UI (p.99). Mechanism: equal gaps make group membership ambiguous; the eye can't tell which neighbor an item belongs to.
**Objective test.** Label-to-referent distance strictly less than label-to-any-unrelated-element. For any stacked pair relying purely on spacing (no border/bg): within-group gap strictly SMALLER than between-group gap — the book's own fix uses 10px within vs 20px between (a 2:1 ratio); equal gaps (20px/20px) fail. Metric form in SPACE-4. On an app screen `[derived]`: the gap between groups holds 2:1 against the gap inside a group, the pass line of SPACE-4; the floor of this rule's ladder is where the grouping itself fails.
**✗ WRONG.** A billing form where each field label sits exactly 20px below the previous field and 20px above its own field — every label equidistant from two fields, group membership unreadable; two words of one name separated so they misparse with a stranger between them.
**✓ RIGHT.** Label 4–8px above its own field, ≥24px from the previous group (≥2:1 around-vs-within); name-pairs set as adjacent phrases; graph labels placed directly on the data, no legend.
**Crop.** UP-03, DI-07, RU-05.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
- **0 — ✗:** any label measurably closer to a wrong element than to its own referent (trail-sign misparse), OR any spacing-only group with within-gap ≥ between-gap (the 20px/20px form) *(source: Universal Principles Proximity p.196–197; Refactoring UI p.99 / #13; Designing Interfaces #7 p.218)*.
- **2** — no outright misparse, but ≥2 labels equidistant/ambiguous between two referents, or a related pair (name pair, label+value) split by an intervening unrelated element with no rescue cue (container/connector) *(source: Universal Principles p.197; Designing Interfaces #7)*.
- **3** — gaps run in the right direction everywhere (within < between) but ≥1 group's ratio <1.5:1 — glance-ambiguous *(source: Designing Interfaces #7 "<1.5× ambiguous" rung; Refactoring UI #13 "1.2:1 still ambiguous")*.
- **4** — all spacing-only groups ≥1.5:1, but a legend/key is used where direct labeling was feasible, or ≤1 labeled pair remains equidistant *(source: Refactoring UI #13 ~1.5:1 threshold; Universal Principles p.196 direct-labeling guideline)*.
- **5 — THRESHOLD:** every label strictly closer to its own referent than to any unrelated element; every spacing-only group within < between at ≥1.5:1; graphs/charts directly labeled (no feasible-legend fail) *(source: Universal Principles p.196; Refactoring UI #13 threshold)*.
- **6** — + every group reaches ≥2:1 between:within (label-to-field ~4–8px vs ≥24px between groups; the book's 10px-within/20px-between fix) *(source: Designing Interfaces #7 floor; Refactoring UI p.99 + #13 "clear ≥2:1")*.
- **7** — + the ratio holds consistently across every grouping type on the screen (labels/fields, list items, icon+count pairs) — zero one-off exceptions *(source: Designing Interfaces #7 7–8; Refactoring UI #13 7–8)*.
- **8** — + blur/squint pass: emergent clusters match the semantic groups exactly — none merge across groups or split within one *[derived: Universal Principles glance-test 9–10 + Refactoring UI squint-test convergence]*.
- **9** — + no related pair anywhere on the surface split or rescued only by a container; direct labeling on ALL data displays *(source: Universal Principles p.196)*.
- **10 — ✓:** proximity alone resolves relatedness with zero ambiguity site-wide (corrected trail-sign standard) AND is reinforced by a second Gestalt cue (similarity/subtle background) *(source: Designing Interfaces #7 9–10; Universal Principles Proximity 9–10)*.
**Weight.** high (3) — Universal Principles: high; Designing Interfaces #7: high.

### GEST-2 — Similarity: same look claims same meaning
**Rule.** Shared color/size/shape asserts functional sameness; color is the strongest similarity cue (degrading as color count grows; never alone — colorblindness), size next (usable for ranking), shape weakest (combine). The inverse binds: two treatments for one role imply a difference that doesn't exist.
**Grounding.**
- Universal Principles (p.226). Guideline: use similarity to show relatedness, with the fewest colours and simplest shapes for the strongest grouping. Accessibility mechanism (p.226 n.2).
- Designing Interfaces (p.218). Mechanism: identical treatment marks peers; precise alignment reinforces the group as one visual line.
**Objective test.** Per action class: all members share the {color, shape, radius, size} treatment tuple; unexplained outliers = fail. Hues encoding one category dimension: ≤~6–7 (grouping effect decreases as color count grows). Grayscale pass: convert the screen to grayscale — every group must still separate (no color-alone encoding).
**✗ WRONG.** One "Save" filled blue, another "Save" elsewhere a plain text link — same role, two treatments implying a phantom difference; 9 background hues as the sole status encoding, indistinguishable in grayscale.
**✓ RIGHT.** One primary-confirm treatment (same fill, radius, size) everywhere the role recurs; statuses encoded as color+icon+label so the grayscale pass still reads.
**Crop.** DI-07.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
- **0 — ✗:** one role carries two systematically different treatments (filled "Save" here, text-link "Save" there — phantom difference), OR a single categorical dimension is color-only with >6–7 hues and fails a grayscale check *(source: Universal Principles Similarity p.226 / scoring 0; Designing Interfaces #8 p.218)*.
- **2** — the false-sameness or false-difference is narrower: exactly one unexplained outlier in one same-role class, or exactly one collision between two different roles (primary/secondary/destructive sharing a tuple) *(source: Universal Principles p.226 — weakest-cue/collision mechanism)*.
- **3** — a secondary encoding exists for SOME but not all color-only states, or hue count is reduced but still >6 without support *(source: Universal Principles scoring 3)*.
- **4** — 2–3 unexplained tuple outliers remain in one same-role class, but no role-to-role collision *(source: Universal Principles p.226 similarity-strength gradient)*.
- **5 — THRESHOLD:** every color-only distinction carries a second independent encoding (icon/shape/label); grayscale/colorblind test passes for at least the majority of states; hue count ≤7 *(source: Universal Principles scoring 5–6 / p.226 n.2 colorblindness)*.
- **6** — + every same-role control class is tuple-uniform (outliers only for documented states: disabled/hover/selected) and no role collisions anywhere *(source: Designing Interfaces #8 p.218 "identical graphic treatment")*.
- **7** — threshold met for ALL states (not just majority), and the primary encoding uses the fewest colors/simplest shapes needed *(source: Universal Principles scoring 7–8 "fewest colors, simplest shapes")*.
- **8** — + peer items presented as "equally interesting alternatives" are precisely aligned to one visual line *(source: Designing Interfaces #8 p.218)*.
- **9** — + zero unexplained tuple outliers anywhere on the surface, hue count ≤6 *(source: Universal Principles p.226 "strongest when the number of colors is small")*.
- **10 — ✓:** full redundant encoding (color + icon/shape + text) across every categorical distinction, verified to survive complete grayscale conversion with zero ambiguity, AND every same-role/peer-alignment case matches the tuple-uniform + precise-alignment standard *(source: Universal Principles scoring 9–10; Designing Interfaces #8 9–10)*.
**Weight.** high (3) — Designing Interfaces #8: high; Universal Principles: med (split noted; DI's "compounds across the product" rationale carries the majority of grounding here).

### GEST-3 — Uniform connectedness: containers and connectors override everything
**Rule.** A shared bounded region or connecting line groups harder than proximity or similarity — strong enough to CORRECT bad positioning, and strong enough to LIE (a border around unrelated things asserts a false group).
**Grounding.**
- Universal Principles (p.246). Repair use: connectedness helps repair poor layouts that are hard to change: controls can be grouped by a shared region drawn with paint or overlay. Mechanism: the boundary/connector carries the grouping regardless of position — the Windows Print dialog's bordered clusters are the worked example (p.247).
**Objective test.** Functionally-related controls that can't be repositioned: a common region (box/tint) or connecting line present, or violation. Inverse audit: enumerate every drawn container on the screen — each must enclose ONLY genuinely related elements; one unrelated occupant = a false-group fail.
**✗ WRONG.** A print dialog scatters copy-count, page-range, and orientation controls with no grouping box — the user can't tell which controls belong to "output range" vs "output format"; elsewhere a panel border wraps a search box plus an unrelated settings toggle, asserting kinship that doesn't exist.
**✓ RIGHT.** Printer / Print Range / Copies each in its own tinted common region — the boundary groups them even where repositioning is infeasible; every container audited to hold one function family only.
**Crop.** UP-04.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
- **0 — ✗:** functionally-related controls (fixed positions, interleaved) are scattered with no shared visual boundary, line, or region — a user cannot tell which controls belong to which function group (the scattered print-dialog) *(source: Universal Principles p.246–247 / scoring 0)*.
- **2** — a region exists for the majority of clusters but ≥2 false-group containers exist (a container holds ≥1 genuinely unrelated occupant), or one container mixes ≥2 function families *(source: Universal Principles p.246 — the same mechanism misused asserts false kinship)*.
- **3** — a boundary exists for some groups but not others, or the grouping regions overlap/are ambiguous *(source: Universal Principles scoring 3)*.
- **4** — all-but-one cluster is bounded, and exactly one container has one unrelated occupant *(source: Universal Principles p.246–247, same mechanism)*.
- **5 — THRESHOLD:** each functional cluster that fixed positioning prevents from being disambiguated by proximity alone sits inside its own bordered/tinted region or is joined by a connecting line — the book's Print-dialog remedy applied; zero false-group containers *(source: Universal Principles p.246–247 scoring 5–6)*.
- **6** — + region boundaries are clean: no overlaps, no ambiguous nesting, no double-draw (border + border) *(source: Universal Principles p.247 "clean" remedy application)*.
- **7** — threshold met and the regions are visually clean with grouping legible at a glance across the whole surface *(source: Universal Principles scoring 7–8)*.
- **8** — + all common regions on the surface use one consistent mechanism (all tint, or all border) — or, if two mechanisms coexist, an observable role rationale distinguishes them (tint for input groups, border for the dialog frame) *[derived: Universal Principles p.246 mechanism consistency + Refactoring UI #33 "one mechanism per component" convergence]*.
- **9** — + a minority-bounded edge case is fully closed: 100% of disambiguation-needing clusters carry a region, zero exceptions *(source: Universal Principles p.246–247)*.
- **10 — ✓:** uniform connectedness deliberately used to override an otherwise poor/legacy layout that can't be repositioned — the book's stated best-use case, applied precisely, with zero false-group containers and one consistent mechanism site-wide *(source: Universal Principles p.246 "especially useful when correcting poorly designed configurations" / scoring 9–10)*.
**Weight.** med (2) — Universal Principles: med (sole scoring source).

### GEST-4 — Continuity and closure: the eye completes implied lines and shapes
**Rule.** Aligned edges form implied lines the eye follows and assumes relationships along; whitespace shapes into implied regions the brain closes — use both deliberately to build flow, and never let an accidental line lead the eye off the path.
**Grounding.**
- Designing Interfaces (p.219). Closure (p.220). Mechanism (p.220). The gaze-directed hero photo (p.221) is the applied case: directional imagery steers the eye through the layout's key elements.
**Objective test.** Trace the implied line formed by the primary elements' aligned edges: it terminates at the intended next action, not off-page or at decoration. Imagery with directional cues (gaze, motion) points INTO the content path, never off-frame. Alignment audit: shared edges among related elements form one continuous line (no small unexplained offsets breaking it).
**✗ WRONG.** A hero photo whose subject gazes off-frame, away from the headline and CTA — the implied line exits the page and takes attention with it.
**✓ RIGHT.** The subject's gaze aimed at the headline, with left-aligned edges carrying one continuous line from headline through body to the CTA.
**Crop.** DI-07.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
- **0 — ✗:** the implied line (gaze direction, aligned edges) runs off-page or dead-ends at a decorative element, pulling attention away from the conversion path — the off-frame hero photo *(source: Designing Interfaces p.220–221 / scoring 0)*.
- **2** — the line doesn't run off-page but ≥3 unexplained edge offsets break continuity among related elements, or a directional-imagery cue points off-frame away from the path *(source: Designing Interfaces p.219 "form a continuous line... assume a relationship" — breaks defeat the mechanism)*.
- **3** — an implied line exists but terminates at a neutral/empty area (doesn't point at wrong content but doesn't help either) *(source: Designing Interfaces scoring 3)*.
- **4** — 1–2 unexplained edge offsets remain, or an implied whitespace shape enclosing unrelated content (false-group closure) *(source: Designing Interfaces p.220 closure mechanism, misapplied)*.
- **5 — THRESHOLD:** the traced line (via alignment or gaze) terminates at the intended next action (headline→CTA); no directional imagery points off-frame *(source: Designing Interfaces p.220–221 scoring 5–6)*.
- **6** — + zero unexplained edge breaks in the shared line among related elements *(source: Designing Interfaces p.219 continuity mechanism)*.
- **7** — multiple aligned elements (headline, subhead, CTA) reinforce ONE continuous line *(source: Designing Interfaces scoring 7–8)*.
- **8** — + closure (implied whitespace shapes) is used deliberately, not accidentally — every implied region corresponds to a real semantic group *(source: Designing Interfaces p.220 scoring 7–8)*.
- **9** — + any directional imagery present (gaze/motion) actively points at the headline/CTA/content path, reinforcing the alignment line *(source: Designing Interfaces p.221 gaze-directed hero example)*.
- **10 — ✓:** full subconscious-guidance chain as in the book's own worked example — gaze + alignment + whitespace all cooperate to route the eye through every important element in order, site-wide *(source: Designing Interfaces p.221 Fig. 4-16 / scoring 9–10)*.
**Weight.** med (2) — Designing Interfaces #9: med (sole scoring source).

### GEST-5 — Chunk via the cheapest sufficient cue
**Rule.** Prefer whitespace to dividers, dividers to boxes, boxes to color blocks — the lightest mechanism that makes grouping unambiguous; and don't reach for a border at all when a background shift or spacing already separates.
**Grounding.**
- Refactoring UI (p.238), p.239, p.240: and sometimes extra spacing alone suffices (p.241). Mechanism: each separator is ink competing with content; the lightest sufficient cue wins.
- Universal Principles (p.224): "Excess is noise" — every needless item steals attention from what matters; and chunking is memory-scoped (p.40). with the explicit misapplication warning that for scan/reference tasks chunking would raise scan time and effort with no benefit.
- Laws of UX (pp.33–36): chunking cues = headings, dividers, whitespace bands; chunking sets no specific limit on the number of items shown at once (p.36).
**Objective test.** Count borders per component: each border coexisting with a background-color difference = likely redundant — remove and verify the region still separates. Groups of ≥5 related items carry ≥1 grouping cue (heading / divider / ≥1.5× group gap vs item gap; an app screen is written at 2:1: SPACE-4 `[derived]`). Memory-bearing strings (phone, code inputs) chunk into 3–5 groups of 3–5 (4±1); scan/reference lists stay flat and dense. Cards `[derived]`: a card encloses a thing one acts on (a clickable item, a form, a panel that opens); a card that wraps content which spacing and alignment would group = a redundant container; no card inside a card, and boxes nest two deep at most. The removal test: take away the border, the shadow, the ground and the radius of a box; when neither the interaction nor the understanding suffers, it was no card. A screen of tiles (a dashboard) is a form the picked look may set: each tile then takes the ONE edge of that look (DEPTH-3), and no tile is nested in another. In a look whose edges are hairlines, a divider or card hairline is the ink at 6 to 15 percent alpha. It sits on a fixed ground, one value per role `[derived]`. Two hairline values for one role = flag; a hairline over a ground that changes is a solid value. A solid border that the picked look names for its card edge (DEPTH-3) is outside this count. The boundary of an input is stronger: it holds 3:1 against its ground (COLOR-6). A box round a group is a card only where a person acts on the box itself: opens it, drags it, chooses it. Where its border, ground and corners can go with no loss, they go (referodesign/refero_skill, MIT).
**✗ WRONG.** A "Contacts" invite modal drawing hard 1px borders around its search box AND its list panel while the modal already sits on a distinct background — separation triple-encoded, result busy. A settings page where every group of three fields sits in its own bordered card, inside a larger card. Dividers in three greys and a blue card border, in a look whose edges are hairlines.
**✓ RIGHT.** Border swapped for a slight row-background shift, or 8px more margin, or, where the picked look uses shadows, a soft shadow (`0 5px 15px hsla(0,0%,0%,.07)`) — ONE mechanism, calm result; the 24-toggle settings list split into labeled sections with 24px between, 12px within. The only card on that page is the plan one can click. Every divider is the ink at 10%; a flat offset-shadow look keeps its named solid borders.
**Crop.** RU-31, UP-19, LU-04.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
- **0 — ✗:** ≥4 redundant borders coexist with a background-color difference between the same two elements (the over-bordered modal class), OR a memory-dependent artifact (phone, code) shows as one flat run of >9 undifferentiated characters with no grouping *(source: Refactoring UI p.238–240 / scoring 0; Universal Principles Chunking scoring 0)*.
- **2** — 2–3 redundant borders remain, or a minority of ≥5-item groups carry a grouping cue *(source: Refactoring UI scoring; Laws of UX #6 chunking-cue mechanism)*.
- **3** — one redundant border removed, others in the same component remain; or grouping applied but misapplied (wrong group sizes, or chunking imposed on a scan/search task where it hurts) *(source: Refactoring UI scoring 3; Universal Principles p.40/224 scoring 3 — explicit misapplication warning)*.
- **4** — exactly one double-encoded separation spot remains (border + bg + spacing on one boundary), all-but-one dense group has a cue *(source: Refactoring UI p.239–240 mechanism-count logic)*.
- **5 — THRESHOLD:** obviously-redundant borders (co-occurring with a bg-color difference) removed everywhere; every ≥5-item related group carries ≥1 grouping cue (heading/divider/≥1.5× gap); memory-dependent content grouped into 3–5 chunks of 3–5 (4±1) and scan/reference lists left flat *(source: Refactoring UI p.240 scoring 5–6; Universal Principles p.40 scoring 5–6; Laws of UX pp.33–36)*.
- **6** — + every separation point carries exactly one mechanism (no double/triple-encoding anywhere) *(source: Refactoring UI p.238–241 "each separator is ink competing with content")*; no card nested in a card `[derived]`.
- **7** — threshold met AND a suitable alternative (bg difference, extra spacing, or a box-shadow where the picked look uses shadows) is substituted wherever separation is still needed after border removal *(source: Refactoring UI scoring 7–8)*.
- **8** — + chunk boundaries match real-world convention (area code/exchange/line for phone numbers) rather than arbitrary splits *(source: Universal Principles scoring 7–8)*.
- **9** — + zero redundant borders anywhere on the surface, all dense groups cue-covered, no exceptions *(source: Refactoring UI p.240; Laws of UX p.36 "does not dictate a specific limit")*.
- **10 — ✓:** matches the book's auto-formatting standard — e.g. (555) 123-4567 — memory-vs-scan distinction correctly applied everywhere, ONE calm separation mechanism used consistently product-wide *(source: Universal Principles scoring 9–10; Refactoring UI scoring 9–10)*.
**Weight.** med (2) — Laws of UX #6: high; Universal Principles (Chunking): med; Refactoring UI #33: low-med. Majority/median = med; the split is noted (LU rates the chunking half high as a structural gate; RU rates the border half a polish check).

### GEST-6 — Grouped navigation beats flat lists
**Rule.** Many destinations/options → labeled clusters (fat menus, sectioned lists), never one undifferentiated run; well-chunked long lists stay scannable far past any count myth.
**Grounding.**
- Laws of UX (p.36), rebuttal: navigation menus need not be memorised because their choices stay visible, so a cap on link count gains nothing. Counter-example: Nike.com's primary nav lists far more than seven items yet stays easy to scan through clear categories and dividers (p.36). Mechanism: recognition of visible, categorized items replaces recall — the 7±2 memory limit doesn't apply to always-visible menus. Full myth-rebuttal in DENS-2.
**Objective test.** Nav/option sets ≥8 items: grouped under labeled headers with divider/whitespace separation between sub-groups; a flat unlabeled run fails regardless of count. A set trimmed to exactly 7 with no stated functional reason = a myth-driven-cut flag, not a pass. `[derived]` On an app screen a sub-group set apart by whitespace alone takes a gap of 2:1 or more against the item gap (SPACE-4); a smaller gap with no divider = fail.
**✗ WRONG.** A 40-link nav column, flat and unlabeled — or the same nav "fixed" by deleting links down to 7 with no grouping added.
**✓ RIGHT.** All 40 links kept, organized into labeled sections with whitespace/divider separation behind hover-reveal categories — nothing removed, everything scannable.
**Crop.** LU-05.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
- **0 — ✗:** one flat unlabeled run of ≥8 items with no grouping, OR evidence of a count-driven trim (items removed with no grouping added to compensate) *(source: Laws of UX p.36 scoring 0; #7 "cut to 7, per Miller's Law" review-note case)*.
- **2** — partial grouping only (some of the set still an undifferentiated run), or sub-group separation present but <1.5× the item gap with no divider *(source: Laws of UX p.36 chunking mechanism)*.
- **3** — grouped but ≥1 sub-group lacks a header, or a set sits at exactly 7 items with no stated functional reason (a myth-cut flag, per the book, not itself a fail but a warning sign) *(source: Laws of UX p.36 #7 "no usability gain... limiting to a specific number")*.
- **4** — headers exist but one catch-all ("Other"/"Misc") holds >25% of items — semantically thin grouping *(source: Laws of UX p.36 chunking-quality gradient)*.
- **5 — THRESHOLD:** every nav/option set ≥8 items is organized under labeled headers with sub-group separation via divider/whitespace (≥1.5× item gap or explicit divider); no count-driven trims *(source: Laws of UX p.36 Nike.com case)*.
- **6** — + every header names a real category (no arbitrary equal-size chunking with no semantic basis) *(source: Laws of UX p.36 categorization mechanism)*.
- **7** — + the full destination set ships whole and grouped — no items removed to hit a count target *(source: Laws of UX p.36 Nike.com "well beyond seven, yet still easy to scan")*.
- **8** — + zero sub-groups lack a header, separation ratio holds consistently across every sub-group on the surface *[derived: Laws of UX #6 + #7 convergence — chunking quality and myth-immunity both fully realized]*.
- **9** — + no catch-all category anywhere, every group's size reflects a genuine semantic boundary, not an arbitrary split *(source: Laws of UX p.36)*.
- **10 — ✓:** matches the Nike-nav standard exactly — the full set (well beyond any arbitrary count) kept whole, organized into labeled sections with clear whitespace/divider separation, scannable at a glance *(source: Laws of UX p.36 scoring 9–10)*.
**Weight.** med (2) — Laws of UX #6 (chunking mechanism): high; Laws of UX #7 (magic-7 anti-pattern): low ("score primarily off whether the result is intact"). Averaged to med; split noted.

### GEST-7 — Orientation: verticals/horizontals read ordered; ≥30° pops out
**Rule.** Vertical/horizontal dominance reads as more ordered and is judged faster than diagonals; an element differing ≥30° in orientation pops out preattentively — usable to flag the one outlier, noisy if accidental; angular displays need ≥30° reference spacing.
**Grounding.**
- Universal Principles (p.176). Pop-out precision, p.176. The clock example makes the threshold concrete (p.177). Mechanism: orientation discrimination is preattentive but coarse — differences under ~30° must be consciously compared, over ~30° they pop out for free.
**Objective test.** Dials/gauges/radial marks: reference spacing ≥30°, or intermediate ticks added to restore reference points. Any rotated label/tilted chip audited for signaling intent — rotation with no intent = accidental pop-out noise (it WILL draw the eye). At most one deliberately rotated outlier per view.
**✗ WRONG.** A 24-hour clock widget with numerals every 15° and no intermediate ticks; a card grid where one badge is decoratively tilted 20°, drawing first fixation for no reason.
**✓ RIGHT.** Radial ticks at every 30° (finer marks only as secondary ticks); rotation reserved for the single element meant to pop — the one flagged outlier in an otherwise vertical/horizontal layout.
**Crop.** UP-11.
**Score — grounded ladder (0→10).** Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
- **0 — ✗:** a dial/gauge/radial display requires angle judgment with reference marks spaced <30° and zero intermediate tick marks — the 24-hour-clock-at-15° case, users must interpolate *(source: Universal Principles p.176–177 / scoring 0)*.
- **2** — spacing is <30° with some anchor ticks added, but not at every increment needed to restore fast judgment; or ≥2 accidental rotations (labels/chips/badges tilted with no signaling intent) *(source: Universal Principles p.176 scoring 3; p.176 pop-out mechanism misapplied)*.
- **3** — marks spaced <30° with SOME added anchors but incomplete coverage *(source: Universal Principles scoring 3)*.
- **4** — exactly one accidental rotation remains, or one oblique section used structurally with no signaling purpose *(source: Universal Principles p.176 oblique-effect gradient)*.
- **5 — THRESHOLD:** angular spacing ≥30° natively, OR (if <30°) tick marks added at 30° increments restoring the empirically-validated fast/accurate judgment threshold; zero accidental rotations *(source: Universal Principles p.176–177 scoring 5–6)*.
- **6** — + the layout's primary lines are vertical/horizontal (no oblique grid or tilted section without purpose) *(source: Universal Principles p.176 oblique effect — vertical/horizontal judged faster)*.
- **7** — threshold met and pop-out is also used deliberately for any element needing pre-attentive detection — at most one deliberately rotated element per view, and it marks the true outlier *(source: Universal Principles scoring 7–8)*.
- **8** — + that deliberate rotation is confirmed to serve its flagging purpose (not decorative), and no more than one exists per view *(source: Universal Principles p.176 pop-out precision "30 degrees or more")*.
- **9** — + zero unexplained obliques anywhere, radial spacing consistently ≥30° across every dial/gauge on the surface *(source: Universal Principles p.176–177)*.
- **10 — ✓:** full application — radial displays at ≥30° native spacing AND deliberate ≥30°-offset pop-out cues used for critical alerts, matching the book's radar-tracking-display case *(source: Universal Principles scoring 9–10)*.
**Weight.** low (1) — Universal Principles: low (sole scoring source).
