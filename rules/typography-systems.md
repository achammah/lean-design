# Typography Systems

Pillars: 1, 4.

---

### TYPE-1 — Constrained type system: few faces, a real scale
**Rule.** 1–2 typefaces at a small set of hand-tuned, whole-pixel sizes with meaningful steps; never a per-instance size zoo. On an app screen `[derived]`: one family, weights 400 to 600, body text 13px or more, labels and meta 12px or more, nothing under 12px, and every other size set as a RATIO to the body text: card and section titles 1.2 to 1.5, the page title about 2, the figure of a tile about 2, and at most ONE figure per screen at 4 to 6 times the body, for the one fact that the screen is read against; 4 to 6 sizes.
**Grounding.**
- About Face (Ch17, p.423). Mechanism: visual efficiency means the eye finds what matters fast; many typefaces fragment attention across low-value elements.
- About Face (Ch17, p.423). Mechanism: near-identical-but-not-identical values read as unintentional sloppiness — the mismatch itself signals "not designed."
- Refactoring UI (p.71–72). Mechanism: at the small end a couple of pixels is a 33% jump; at the large end 20px is only 4% — linear scales waste decision time and breed inconsistency.
- Refactoring UI (p.104): a modular (ratio-based) type scale ends up with many sizes that fall between pixels and "you usually need more sizes" than a clean ratio provides. Mechanism: hand-crafted rounded scales beat mathematically "pure" ones for interface work.
**Objective test.** Count active typefaces per screen: ≤2. Count distinct type sizes: ≤~5–6 on a dense screen. Every size a whole (non-fractional) pixel on the defined scale — any `.xxx`px value is an unrounded modular-scale artifact. For the sizes in use on one surface, compute `(value[n+1] − value[n]) / value[n]` for every adjacent pair: each step ≥ ~25% (the defined scale may hold closer steps at its small end, as the ✓ example does `[derived]`). Two sizes nearly-but-not-exactly equal = SPACE-3 violation (make them identical or meaningfully different). App screens `[derived]`: count rendered sizes: 4 to 6, read at the design window and as ratios to the body text: labels and meta 0.75 to 1 (never under 12px), card and section titles 1.2 to 1.5, the page title about 2, the figure of a tile about 2, and at most ONE figure per screen at 4 to 6 (a second one = flag); a screen whose every text sits under 1.9 times its body has no first thing to read (HIER-1); inside one layout the sizes follow the window by ONE factor for the whole page, so that every ratio stays, and no heading has a fluid size of its own (a layout for a phone sets its own ratios: LAY-6); they are whole pixels at the design window, and are read there; the body with its labels and meta is the one defined close pair; the other steps are ≥ ~20% (the 25% test applies to the sizes in use on a showcase page, whose headline is display text; the one large figure of an app screen does not make it such a page); weights in use are 400, 500 and 600 only (never 700 or 800, no light weight under 20px); "bold" as a weight to write, in a rule or an example of this library, reads on an app screen as the heaviest of these weights (the contrast floor of COLOR-6 keeps its own measure of bold text); inside one role emphasis is one weight step, never another size; labels in sentence case; small spaced capitals only for the group labels of a side bar and for column heads, with a letter spacing of 0.05em to 0.10em; a heading of 24px or more takes -0.01em to -0.02em, and body text takes none; never a small label in capitals above a heading (HIER-12). The rungs below read "step" and "near-duplicate" with this reading.
**✗ WRONG.** A furniture-listing card using 10 different font sizes; a dashboard mixing a serif headline font, a rounded sans for buttons, monospace numbers, and a script "tip of the day" widget; a 4:5-ratio modular scale from 16px yielding 12.8, 20, 25, 31.25, 39.06px — fractional and inconsistently spaced. A working screen that opens on a 40px headline sentence; labels at 10px in heavy capitals.
**✓ RIGHT.** One family, 3 weights, a hand-crafted 12/14/16/18/20/24/30/36/48/60/72px scale — every value a round pixel, the steps widening as the sizes grow. An app screen takes few of these steps, each as a ratio to its body text: 14px body, 12px labels, a page title and tile figures at about 2 times the body (28 or 30px), at most ONE figure at 4 to 6 times (56px or more), weights 400, 500 and 600 `[derived]`.
**Crop.** RU-03 (p.99–107 — the too-many-font-sizes furniture card ✗ vs the 10-step hand-crafted 12–72px scale ✓).
**Score — grounded ladder (0→10).**
- **0 — ✗:** ≥4 active typefaces on the screen, OR ≥9 distinct rendered type sizes, OR ≥2 fractional (`.xxx`px) sizes from an unrounded modular scale *(source: About Face Ch17 p.423 "one or two typefaces… a few sizes"; Refactoring UI p.104 fractional-scale artifact)*.
- **2** — exactly 3 typefaces, or 7–8 distinct sizes, or ≥2 adjacent scale steps under ~25% *(source: About Face p.423; Refactoring UI p.71–72 "no two values… closer than about 25%")*.
- **4** — ≤2 typefaces and ≤6 sizes, but exactly one residual defect: one fractional value, one sub-25% step, or one nearly-equal-but-not-identical size pair (<10% apart) *(source: Refactoring UI p.71–72, p.104; About Face p.423 "adjust them to be the same size")*.
- **5 — THRESHOLD:** ≤2 typefaces, ≤6 distinct rendered sizes, every size a whole pixel, every adjacent step ≥ ~25%, zero near-duplicate (<10% apart, non-identical) pairs *(source: About Face p.423; Refactoring UI p.71–72, p.104)*. On an app screen: 4 to 6 rendered sizes at the design window, each a ratio to the body text (labels 0.75 to 1 and never under 12px, card titles 1.2 to 1.5, page title and tile figures about 2, at most ONE figure per screen at 4 to 6), the body with its labels as the one defined close pair, the other steps ≥ ~20% `[derived: the app-screen reading]`.
- **6** — + every rendered size drawn from ONE defined scale, not ad-hoc values that happen to comply *(source: Refactoring UI p.71–72 — a "system… truly useful")*.
- **7** — + the scale is hand-crafted and rounded: tight steps at the small end, widening toward the large end, zero fractional values anywhere in the defined scale *(source: Refactoring UI p.104)*.
- **8** — + weight/size differences each traceable to a reason — no two treatments differing without a role distinction (verify: pick any two differing text styles, name the role each encodes) *(source: About Face p.423 "every difference… should be there for a reason")*.
- **9** — + the defined scale is sufficiently dense for real use (~8–10 type steps) and visibly reused across the whole surface with no off-scale one-offs *[derived: Refactoring UI p.104 ✓ 12–72px scale + p.71–72]*.
- **10 — ✓:** one family, ~3 weights, a 12–72px-class hand-crafted whole-pixel scale, the steps widening as the sizes grow, zero unjustified variation anywhere on the surface *(source: Refactoring UI p.104 ✓ example; About Face p.423)*. On an app screen the same holds for its 4 to 6 sizes: the one defined close pair, the other steps ≥ ~20%, with at most ONE figure at 4 to 6 times the body, at weights 400 to 600 `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — both experts high (Refactoring UI: a foundational system decision for consistency; About Face: "directly gates scannability; a top-line craft signal").

### TYPE-2 — Line-height: proportional to measure, inverse to size
**Rule.** Longer lines need MORE leading (the eye must re-find the next line); larger text needs LESS (headlines near 1.0, body ~1.5); no universal value.
**Grounding.**
- Refactoring UI (p.125). Mechanism: a 1.5 line-height great for body copy is absurd for a large headline, which needs closer to 1.
- Refactoring UI (p.123). Mechanism: leading exists to let the eye reliably relocate the next line after the horizontal return sweep.
- Universal Principles (p.148): leading (baseline-to-baseline) = type size + 1 to 4pt for standard text. Mechanism: a documented optimal band, not taste.
**Objective test.** (1) Measure > ~75ch → line-height ≥ 1.75–2, not the default 1.5. (2) Headline ≥ 30px → line-height ~1.0–1.1; body-value leading (1.5) on a 40px headline = fail. (3) Standard body text: leading within size + 1–4pt. Visual check: gaps between headline lines look tighter than gaps between body-paragraph lines, never looser.
**✗ WRONG.** A long-form paragraph set ~120 characters wide at line-height 1.25 — readers lose their place, re-reading or skipping lines. A two-line headline at line-height 1.5 (the same value as its body text) with gaping vertical space between its lines.
**✓ RIGHT.** The wide paragraph raised to 1.75, giving the eye enough vertical separation to track lines. The headline dropped to 1.0, reading as one cohesive block over a separately tuned, airier body paragraph.
**Crop.** RU-21 (p.123 — 1.25 ✗ vs 1.75 ✓ at the same wide measure; p.125 — headline at 1.5 ✗ vs 1 ✓).
**Score — grounded ladder (0→10).**
- **0 — ✗:** any wide block (>~75ch) at line-height ≤ 1.3, OR any headline ≥ 30px at body-value leading (~1.5) *(source: Refactoring UI p.123 "1.25" wide-measure fail; p.125 headline-at-1.5 fail)*.
- **2** — ≥2 wide-measure blocks below 1.75, or ≥2 headlines at body-value leading *(source: Refactoring UI p.123, p.125)*.
- **4** — exactly one residual defect: one wide block below 1.75 while others comply, OR one headline at body-value leading, OR body leading more than 1pt outside the size+1–4pt band *(source: Refactoring UI p.123, p.125; Universal Principles p.148)*.
- **5 — THRESHOLD:** every body block > ~75ch has line-height ≥ 1.75, every headline ≥ 30px has line-height ≤ ~1.2, and standard body leading sits within size + 1–4pt *(source: Refactoring UI p.123, p.125; Universal Principles p.148)*.
- **6** — + wherever a multi-line headline sits near body copy, its inter-line gaps read visibly tighter than the body's *(source: Refactoring UI p.125 mechanism)*.
- **7** — + body leading holds precisely within the size+1–4pt band across ALL body text on the surface, not only a spot-checked sample *[derived: Universal Principles p.148]*.
- **8** — + every leading value is chosen proportionally to its own measure/size pairing (no reused value copy-pasted across a differently-measured block) *(source: Refactoring UI p.123 "leading and paragraph width should be proportional")*.
- **9** — + the same measure-to-leading mapping is reused consistently site-wide — no one-off leading values *[derived: Refactoring UI p.123, p.125]*.
- **10 — ✓:** wide blocks at 1.75–2, headlines at ~1.0–1.1, body leading in the UP band everywhere, headline gaps visibly tighter than adjacent body gaps, zero exceptions on the surface *(source: Refactoring UI p.123, p.125; Universal Principles p.148)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface (e.g. no multi-line text).
**Weight.** med (2) — Refactoring UI: medium; Universal Principles rates the umbrella Legibility entry high, but its high weight is carried by TYPE-5; noted.

### TYPE-3 — Alignment follows reading and data type
**Rule.** Left-align long-form text (centering only for ≤2–3-line independent blocks — or shorten the copy); right-align numeric columns so decimals stack; justified text requires hyphenation; baseline-align mixed sizes on one line, never center-align them.
**Grounding.**
- Refactoring UI (p.128–129). Mechanism: ragged centered wrap lines read as awkward once a block runs long.
- Refactoring UI (p.130). Mechanism: stacked decimals turn comparison into a purely spatial scan.
- Refactoring UI (p.130–131): justified text creates awkward gaps between words, so hyphenation should be on whenever text is justified. Mechanism: without word-breaks, lines forced to fill the measure stretch inter-word spaces.
- Refactoring UI (p.119–120). When text is close together "the awkward alignment becomes more obvious." Mechanism: eyes expect different sizes to share a baseline, not a center — center-alignment reads subtly off at tight spacing.
**Objective test.** (1) Centered block > 3 lines = fail — shorten the copy or left-align. (2) `text-align` on currency/quantity/percent columns must be `right`. (3) `text-align: justify` without `hyphens: auto` = automatic fail. (4) Rows mixing font sizes: `align-items: baseline`, not `center`; manually, the smaller text's base sits on the large text's baseline (ignoring descenders), not floating mid-height. (5) Figures in tables, stats and counters use even-width (tabular) numerals, so that digits stack `[derived]`.
**✗ WRONG.** One centered feature blurb running long and ragged beside short siblings; a stock table left-aligning Price/Chg/Mkt Cap so decimals wander; a justified paragraph with stretched word-gaps and no hyphenation; a card header vertically centering a large title against small "Refresh · See all" links, the links floating slightly high.
**✓ RIGHT.** Copy shortened to match its siblings (or the block left-aligned); numeric columns right-aligned with every decimal stacked; `hyphens: auto` added to the justified text; the header switched to `align-items: baseline` — same content, visibly resolved.
**Crop.** RU-20, RU-21 (p.118–120 "Who to follow" center- vs baseline-aligned; p.130 stock table; p.130–131 justification pair).
**Score — grounded ladder (0→10).**
- **0 — ✗:** ≥2 violations among {centered long-form block >3 lines, numeric column left/center-aligned, justified block without hyphenation, mixed-size row center-aligned} *(source: Refactoring UI p.128–131, p.119–120)*.
- **2** — exactly 1 violation among the four checks *(source: Refactoring UI p.128–131, p.119–120)*.
- **4** — zero violations, but at least one numeric column's decimals aren't fully stacked (inconsistent decimal precision) or one baseline-aligned row is off by a few px *(source: Refactoring UI p.130, p.119–120)*.
- **5 — THRESHOLD:** zero centered blocks >3 lines, every numeric column right-aligned with decimals stacked, every justified block has hyphenation enabled, every mixed-size row baseline-aligned *(source: Refactoring UI p.128–131, p.119–120)*.
- **6** — + centering (≤3 lines) reserved only for genuinely independent short content, never sitting beside longer siblings *(source: Refactoring UI p.128–129)*.
- **7** — + all numeric columns share consistent decimal precision so the stack is exact, not merely aligned *[derived: Refactoring UI p.130]*.
- **8** — + baseline alignment of mixed sizes verified across the WHOLE surface, not spot-checked on one row *(source: Refactoring UI p.119–120)*.
- **9** — + reading-direction alignment (LTR/RTL) consistently honored with zero exceptions *(source: Refactoring UI p.128–129)*.
- **10 — ✓:** all four checks pass everywhere, centering reserved for short independent blocks only, decimals stacked exactly, baseline alignment universal *(source: Refactoring UI p.128–131, p.119–120)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2) — Refactoring UI splits this across two entries: alignment-direction/numeric/justify medium, baseline-alignment low ("narrow, automatable"); the broader medium entry governs; noted.

### TYPE-4 — Measure: keep line length in a readable band
**Rule.** Paragraphs at ~45–75 characters per line (fastest reading 35–55 per UP); cap paragraph width independently even inside wider containers — mixed widths in one section beat forced uniformity.
**Grounding.**
- Refactoring UI (p.114). Mechanism: outside the band, the return sweep loses the line (too wide) or the rhythm chops (too narrow).
- Refactoring UI (p.116). Mechanism: a paragraph sharing a section with a wider component still takes its own max-width.
- Universal Principles (p.148): a line length of about 3 to 5 inches, roughly 10 to 12 words or 35 to 55 characters, reads fastest. Mechanism: the empirical reading-performance optimum sits narrower than the aesthetic ceiling.
**Objective test.** Count characters on a representative rendered full line: outside 45–75 = fail (~120ch is the book's flagged example); 35–55 is the reading-speed optimum for long-form. Width set in em: ~20–35em (typically ~34em). A paragraph inheriting full container width beside a wider element (icon row, image grid) instead of its own independent `max-width` = flag. A table is no paragraph: a table row may run to about 120 characters `[derived]`.
**✗ WRONG.** A hero section sets its intro paragraph to `max-width: none`, stretching it past 100 characters to match the three-column icon row beneath — needlessly wide next to short wrapped icon labels.
**✓ RIGHT.** The paragraph gets its own `max-width: 34em`, centered above the wider row, landing in the 45–75ch band even though the container is wider.
**Crop.** RU-20 (p.114 — the ~120ch Moby-Dick paragraph flagged too wide; p.115–116 — `max-width: none` ✗ vs `34em` ✓).
**Score — grounded ladder (0→10).**
- **0 — ✗:** any paragraph's representative rendered line < 35ch or > 90ch *(source: Refactoring UI p.114 — the ~120ch flagged example)*.
- **2** — ≥2 paragraphs at 76–90ch (near-miss), or ≥2 paragraphs inheriting full container width beside a wider sibling with no independent cap *(source: Refactoring UI p.114, p.116)*.
- **4** — one residual defect: exactly one paragraph at 76–90ch, OR one paragraph lacking its own `max-width` beside a wider element, OR width capped in fixed px rather than em/ch *(source: Refactoring UI p.114–116)*.
- **5 — THRESHOLD:** every paragraph's representative line sits at 45–75ch, width capped in em (~20–35em) or equivalent, every paragraph in a mixed-width section carries its own `max-width` *(source: Refactoring UI p.114–116)*.
- **6** — + on surfaces whose primary job is sustained reading, the measure sits within the 35–55ch reading-speed optimum *(source: Universal Principles p.148)*.
- **7** — + the width-capping mechanism is applied consistently (same em/ch-based logic reused across paragraphs, not case-by-case) *[derived: Refactoring UI p.114–116]*.
- **8** — + band compliance verified against the actual RENDERED output across breakpoints, not just the authored CSS value *[derived]*.
- **9** — + paragraph widths are intentionally varied by component type (body paragraph vs caption vs list item) rather than forced to one uniform width *(source: Refactoring UI p.116)*.
- **10 — ✓:** full band+mechanism compliance everywhere, UP optimum met wherever reading is the primary job, mixed-width independence total, zero exceptions *(source: Refactoring UI p.114–116; Universal Principles p.148)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no paragraph text on the surface.
**Weight.** med (2) — Refactoring UI: medium ("core readability metric wherever there's paragraph copy"); Universal Principles' high applies to the composite Legibility bundle (carried by TYPE-5); noted.

### TYPE-5 — Legibility floors are objective
**Rule.** Data-bearing text takes adequate size, real contrast, flat backgrounds, and correct leading; undersized or low-contrast type on working surfaces harms comprehension regardless of elegance.
**Grounding.**
- Universal Principles (p.148). Mechanism: these are measured reading-performance thresholds, not stylistic preferences.
- Universal Principles (p.148, note 4). Mechanism: passing the numeric contrast threshold does not guarantee legibility — rendering context (inverse text, textured grounds) can still defeat it.
- Universal Principles (p.148): leading = type size + 1 to 4pt; background a flat, non-patterned fill. Designing Interfaces Ch.5 (pp.260–279) treats typography/readability floors as objective craft prerequisites — the repetition of a constrained visual system, not any single nice element, is what reads as designed.
**Objective test.** Body/data size ≥ 9pt-equivalent (larger for low-res/senior audiences) and ≥ the platform floor. On an app screen that floor is 12px `[derived]`: no label, meta line or badge sits below it. Contrast ≥ 70% for long-form reading performance (in addition to COLOR-6's WCAG check — the two are separate thresholds). Background behind text: flat, non-patterned. Leading within size + 1–4pt. Secondary/muted text still passes the floors. Measure against the app's OWN scale for consistency.
**✗ WRONG.** 11px grey-on-grey metadata carrying decision-relevant values; white body copy over a subtly textured gradient at ~110 characters per line — the contrast number passes while texture and measure independently degrade legibility.
**✓ RIGHT.** Data text on-scale and on-contrast over a flat fill, column constrained to ~60–65 characters; texture reserved for non-text regions.
**Crop.** none (measured checks; UP p.149 comparison grid available — serif vs sans, justified vs ragged, monospaced vs proportional).
**Score — grounded ladder (0→10).**
- **0 — ✗:** ≥2 violations combined across {size floor, contrast floor, flat ground, leading floor, on-scale sizing} *(source: Universal Principles p.148)*.
- **2** — exactly 1 violation among the five checks *(source: Universal Principles p.148)*.
- **4** — zero violations, but the passing values sit right at the floor with no margin (e.g. exactly 9pt-equivalent, exactly 70% contrast) — fragile compliance *[derived: Universal Principles p.148 "optimal" band]*.
- **5 — THRESHOLD:** zero violations across all five checks — size ≥9pt-equivalent and ≥ platform floor (incl. muted/secondary text), contrast ≥70%, flat non-patterned ground, leading within size+1–4pt, every size on the app's own scale *(source: Universal Principles p.148)*.
- **6** — + size and contrast sit comfortably ABOVE the floor, not merely passing at the edge *[derived: Universal Principles p.148 note 4]*.
- **7** — + inverse/high-contrast text checked for visual "bleed" against textured or bright grounds even where the numeric contrast value passes *(source: Universal Principles p.148, note 4)*.
- **8** — + secondary/muted text independently re-verified against every floor, never assumed exempt *(source: Universal Principles p.148)*.
- **9** — + all five floors verified across the FULL surface, not a sampled subset *[derived]*.
- **10 — ✓:** all floors cleared with margin everywhere, zero bleed risk, muted text included, universal on-scale sizing, zero exceptions *(source: Universal Principles p.148)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no data-bearing text on the surface.
**Weight.** high (3) — Universal Principles: high (measured reading-performance thresholds; Legibility is the umbrella entry, whose composite high weight lands here).

### TYPE-6 — Link styling budget
**Rule.** In link-dense contexts, not every link takes the loud treatment: primary content links carry weight/darker color; genuinely ancillary links may reveal affordance on hover only — balanced against AFFORD-2 (something must still signal interactivity where discovery matters, and hover doesn't exist on touch).
**Grounding.**
- Refactoring UI (p.126): standard blue/underlined styling matters in prose, but where nearly everything is a link, the standard link style overwhelms the paragraph. Mechanism: link emphasis is proportional to link density — when everything shouts, nothing is emphasized.
- Refactoring UI (p.127). Mechanism: a demotion ladder — weight/darkening for primary, hover-only for secondary.
- Don't Make Me Think (p.187). Mechanism: any hover-only affordance silently disappears on touch and needs a visible-at-rest or tap equivalent.
**Objective test.** Count link-styled elements in one view: >4 elements all in the traditional blue/underline treatment = overload — demote per the ladder (primary → weight/darker color; secondary → hover-only). Audit every hover-only link: on touch surfaces it must remain discoverable via position/context, an always-visible cue, or a tap equivalent — any hover-only behavior with no touch equivalent fails. The ladder is for a link that stands alone `[derived]` (a title in a grid, an item of a list, a credit line): a text action inside running text keeps its underline at rest (AFFORD-2).
**✗ WRONG.** A video-thumbnail grid rendering every title in blue underline — four cards, four blue titles, all shouting equally though none is more clickable than the others.
**✓ RIGHT.** Titles as plain dark, slightly bold text — still clearly each card's click target by position; a rare credit-line link carries no distinction at rest and underlines on hover, with an always-visible treatment on touch viewports.
**Crop.** RU-21 (p.126–127 — all-blue grid ✗ vs weight-only titles ✓ vs hover-only secondary link).
**Score — grounded ladder (0→10).**
- **0 — ✗:** >6 loud (blue/underline) link elements in one view, OR ≥2 hover-only links with no touch equivalent *(source: Refactoring UI p.126–127; Don't Make Me Think p.187)*.
- **2** — 5–6 loud-link elements in one view, or links demoted but into one uniform treatment with no primary/secondary grading *(source: Refactoring UI p.126–127)*.
- **4** — ≤4 loud links (count threshold met) but exactly one hover-only link lacks a touch equivalent, or the demotion ladder shows only a single tier *(source: Refactoring UI p.127; Don't Make Me Think p.187)*.
- **5 — THRESHOLD:** ≤4 loud-treatment link elements per view, two distinct demotion tiers present (primary = weight/darker color, ancillary = hover-only/rest-quiet), every hover-only link has a touch equivalent, every primary link recognizable at rest *(source: Refactoring UI p.126–127; Don't Make Me Think p.187)*.
- **6** — + ancillary links are consistently hover-only/rest-quiet across the WHOLE surface, not just the audited view *[derived]*.
- **7** — + touch equivalents verified via actual tap-target behavior, not merely assumed present *(source: Don't Make Me Think p.187)*.
- **8** — + the primary/secondary tiering rule is documented as a reusable pattern, not decided ad hoc per screen *[derived]*.
- **9** — + link density itself is minimized where feasible (fewer, better-targeted links) rather than relying on demoted styling alone *[derived: Refactoring UI p.126 mechanism]*.
- **10 — ✓:** link-dense views never overload with the loud treatment, the demotion ladder applies consistently, zero touch-discoverability regressions anywhere *(source: Refactoring UI p.126–127; Don't Make Me Think p.187)*.
Score = highest rung whose condition AND every rung below it hold. N/A if the view is not link-dense (≤4 links total).
**Weight.** med (2) — Don't Make Me Think: med (no-hover compensation, "critical when a touch surface ships"); Refactoring UI: low-med ("matters specifically in link-dense contexts"); majority med, noted.

### TYPE-7 — Readability is about language, not rendering
**Rule.** User-facing prose is simple, active-voice, jargon-light — matched to the audience's level, without over-simplifying away precision.
**Grounding.**
- Universal Principles (p.198). Mechanism: readability is a property of the language itself, distinct from legibility (rendering clarity).
- Universal Principles (p.198). And: "do not write for the formula" — readability formulas are only rough guides and should not outweigh other considerations. Mechanism: the target is a MATCH to the audience's level, not a minimum — dumbing down technical copy destroys the precision its audience needs.
**Objective test.** Run the copy through a readability formula (the book cites Fry's Graph: average sentence count and syllable count per 100-word sample) and compare the estimated grade level against the intended audience's reading level — pass = match, not "as low as possible." Technical audiences get precise technical copy; consumer surfaces get plain prose. See copy-and-language.md.
**✗ WRONG.** A developer-facing API error reading "Oopsie! Something went a lil wonky, sorry!" — a childish register that obscures the technical meaning the developer needs.
**✓ RIGHT.** Request failed: missing required field `apiKey`. See docs/auth for setup. — plain, active-voice, AND precise for its actual audience.
**Crop.** none (UP p.199 — Fry's Readability Graph, college-level vs 4th-grade passages on the same content).
**Score — grounded ladder (0→10).**
- **0 — ✗:** estimated grade level of a 100-word sample more than ±2 grades from the intended audience (either direction), OR any system/error message in childish or filler register in place of the actionable fact *(source: Universal Principles p.198; example p.129-style "Oopsie, went a lil wonky")*.
- **2** — grade level within ±2 grades but not ±1, or <60% of sampled sentences active-voice *(source: Universal Principles p.198)*.
- **4** — one residual defect: grade level within ±1 but active voice only 60–79%, or exactly one register mismatch *(source: Universal Principles p.198)*.
- **5 — THRESHOLD:** grade level within ±1 of the intended audience, ≥80% active voice in the sampled passage, zero register mismatches, no childish/filler system messages *(source: Universal Principles p.198)*.
- **6** — + technical precision is preserved for technical audiences even where sentence structure is simplified — no meaning lost to the simplification *(source: Universal Principles p.198 "do not write for the formula")*.
- **7** — + the readability-formula check is run on multiple samples across the surface, not one passage *[derived]*.
- **8** — + register stays consistent across ALL user-facing prose classes (errors, empty states, tooltips), not just primary copy *[derived]*.
- **9** — + the match is corroborated by actual audience feedback/testing, not the formula alone *(source: Universal Principles p.198 — formulas are "primitive guides")*.
- **10 — ✓:** grade-level match precise and audience-verified, near-100% active voice, zero register mismatches, technical precision retained, consistent across the whole surface *(source: Universal Principles p.198)*.
Score = highest rung whose condition AND every rung below it hold. N/A if the surface carries no user-facing prose.
**Weight.** med (2) — Universal Principles: med (formulas are "primitive guides"; the target is a match, not a minimum).

### TYPE-8 — A typeface is chosen: the default faces need a reason [derived]
**Rule.** The typeface is a decision of the look. One default sans at one weight for everything is nobody's decision: the family is named by the brand or the picked look, weights carry roles, and type is never dressed up: no monospace as a "technical" costume, no gradient-filled text (the one case apart is the shimmer of a working label: CRAFT-5), no decorative serif or italic word inside a heading.
**Grounding.** Derived — no book states it; owner feedback named it, and two quotes of this file entail it:
- About Face, quoted under TYPE-1, Ch17, p.423 Mechanism: a face that was never chosen has no reason; the reader recognises the default of the tool that made the screen.
- About Face, quoted under TYPE-1, Ch17, p.423 Mechanism: restraint is the rule, and inside it the weights must still do work: one weight throughout removes the roles that TYPE-1 rung 8 asks each difference to carry.
- Convergence: a system stack or one workhorse family is in order as the body face of an app. What fails is the unchosen default: the same face on every generated product, at one weight, with a costume where a role was needed.
**Objective test.** (1) The design lock names the family and where it comes from (the brand record, or the picked look): a face of the default set (e.g. Inter, Roboto, Open Sans, Lato, Montserrat, Poppins) with no such line = flag. (2) Count the weights in use: one weight throughout = fail; two or three, each with a role, = pass. (3) Monospace appears only on code, identifiers and aligned figures. (4) No text is filled with a gradient; the one case apart is the moving shimmer of a working label while its job runs (CRAFT-5). (5) No single serif or italic word sits inside a sans heading as decoration. (6) Details: curly quotes, a real ellipsis, a price never split from its unit.
**✗ WRONG.** Inter at 400 for titles, labels, figures and body alike; a mono face on every label to look "technical"; a headline filled with a purple gradient; one italic serif word in the page title.
**✓ RIGHT.** The brand's own family, or the family the owner picked on a rendered direction: 600 for titles, 500 for labels and figures, 400 for body; mono only for an order number.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** one default face at one weight for everything, AND a costume (monospace as decoration, gradient text, or a decorative serif or italic word) `[derived]`.
- **2** — one default face at one weight for everything, no costume `[derived]`.
- **4** — weights carry roles, but the family is a default that neither the brand record nor the lock names, or one costume remains `[derived]`.
- **5 — THRESHOLD:** the family is named by the brand record or the design lock; 2 to 3 weights in use, each with a role; no monospace costume, no gradient text (the shimmer of CRAFT-5 apart), no decorative serif or italic word *(source: About Face p.423 "there for a reason")* `[derived]`.
- **6** — + monospace appears only on code, identifiers and aligned figures `[derived]`.
- **7** — + every weight difference maps to one role across the screen (the check of TYPE-1 rung 8) *(source: About Face p.423)* `[derived]`.
- **8** — + typographic details hold: curly quotes, a real ellipsis, a price never split from its unit `[derived]`.
- **9** — + the same family and the same weight roles on every screen of the app (XCON-1) `[derived]`.
- **10 — ✓:** with the name hidden, the type alone reads as this product's: a chosen family, weights with roles, zero costume anywhere on the surface `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by TYPE-1 (high).
