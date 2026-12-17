# Cross-Surface Consistency

Pillar 4 in full: every element fits the app it lands in — same rule-set, same behavior, same vocabulary — while staying crafted. Two layers: internal system consistency (the screen obeys its own small rule-set) and sibling consistency (the screen matches the rest of the app).

---

### XCON-1 — Same role, same treatment — everywhere
**Rule.** Elements with one semantic role (primary buttons, card headers, severity chips, selection states, the same OBJECT class on different canvases/media) look and behave identically across every surface; visual difference is correctly read as meaning difference.
**Grounding.**
- *Universal Principles* (p.56). Mechanism: sameness lets learning transfer, so attention frees for the task instead of re-decoding each surface; the book names four kinds — aesthetic, functional, internal, external.
- *Designing Interfaces* (p.218). Mechanism: shared styling is a functional claim — a different treatment tells users (correctly or not) that the thing behaves differently.
- *About Face* (Ch17, p.431): the design-language argument — ad hoc per-screen choices, even individually fine, never accumulate into a coherent product.
**Objective test.** Build a role×surface matrix: for each recurring role/object class, list every rendering and interaction model across screens and media. All members of a class share the same {color, shape, corner-radius, size, position-in-group, interaction model} tuple; any role with >1 treatment absent a documented state reason (disabled/hover/selected) = defect. The same object class behaving differently on two sibling surfaces is the highest-severity form. Count deviations — 0 = internally consistent.
**✗ WRONG.** Delete is a red trash icon top-right on one screen, a grey "X" text link bottom-of-card on another; annotations on one canvas open popovers on click while the sibling canvas uses differently-styled inline panels for the same annotation objects.
**✓ RIGHT.** One destructive treatment, one confirm pattern, one position rule product-wide; one annotation grammar identical on every canvas the object appears on; a genuinely different role (destructive delete vs primary confirm) gets its own deliberately distinct, consistent treatment.
**Crop.** UP-15 (Universal Principles p.57 — identical logo/color/typeface across locations); Designing Interfaces Fig. 4-13 (p.219).
**Score (0–10).**
> - **0** — a recurring pattern (delete action, status badge, primary button, same object class on different canvases) has a different color/icon/position per screen with no functional justification *(source: Universal Principles — Consistency p.56; Designing Interfaces — Gestalt Similarity Fig.4-13 p.218)*.
> - **2** — consistent within one section but breaks in 1-2 other areas of the product — a partial audit fail *(Universal Principles — Consistency p.56)*.
> - **3** — same-role controls mostly consistent but one unexplained outlier exists in a class of ≥4 same-role controls *(Designing Interfaces — Gestalt Similarity p.218)*.
> - **5 — THRESHOLD:** zero unjustified deviations found in a full instance audit of a given recurring pattern (same icon/color/position/wording everywhere it appears); every member of a same-action-class shares the {color, shape, corner-radius, size} tuple, any outlier a documented state (disabled/hover/selected) *(Universal Principles — Consistency p.56; Designing Interfaces — Gestalt Similarity p.218)*.
> - **6** — threshold met AND the same object class behaves identically (interaction model, not just look) on every sibling surface/canvas it appears on *[derived — extends the visual-match test both books define to the behavioral dimension the principle's own Rule names]*.
> - **7** — threshold met across MULTIPLE recurring role classes (≥3), not just one spot-checked pattern, including internal consistency across the design system's own building blocks *(Universal Principles — Consistency p.56)*.
> - **8** — + recurring actions (delete, confirm, close) hold the same position-in-group on every surface, zero deviations *(Universal Principles — Consistency "position" dimension p.56)*.
> - **9** — + genuinely distinct roles (destructive vs primary) each carry their OWN consistent, deliberately distinct treatment, used to signal the difference *(Designing Interfaces — Fig.4-13 "distinguishing one item via a deliberate accent" p.219)*.
> - **10** — all four kinds — aesthetic, functional, internal, external — verified consistent, including alignment with platform/external convention where relevant *(Universal Principles — Consistency p.56-57, the Bob Evans franchise-identity standard)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Universal Principles: high; Designing Interfaces (Gestalt Similarity): high.

### XCON-2 — A design language: few recurring visual words
**Rule.** A deliberate vocabulary — a corner radius, an accent, a card treatment, a type scale, a copy tone — recurs across screens and accumulates into a recognizable product feel; per-screen invention never adds up.
**Grounding.**
- *About Face* (Ch17, p.431). Mechanism: recognition and brand association come from composition of a small vocabulary, not from any single good screen.
- *Refactoring UI* (p.20, p.25): typeface voice, color, border radius, copy tone are chosen once; on radius specifically: pick one corner style for the whole interface; square mixed with rounded looks worse than either alone. Mechanism: each axis telegraphs personality; independently-decided components send contradictory signals.
**Objective test.** A reviewer unfamiliar with the internal system names the product's 3–5 recurring visual words (radius, accent, card treatment, type scale, tone) after seeing 3 unrelated screens — and can predict a 4th screen's styling from them. Failure to name a consistent set = language missing. Secondary check: exactly one radius convention (square OR rounded) across the interface; mixed conventions = fail.
**✗ WRONG.** Screen A: 4px-radius flat cards; screen B: 16px-radius shadowed cards; screen C: square outlined cards — three personalities, no product.
**✓ RIGHT.** One radius scale (a box in a box follows SPACE-3), one elevation token, one accent for primary actions, one copy register — screen D's styling is guessable sight-unseen.
**Crop.** RU-32 (Refactoring UI pp.20–26 personality axes).
**Score (0–10).**
> - **0** — 3 unrelated screens each invent their own vocabulary (corner radius, card treatment) with zero overlap *(source: About Face — design language Ch.17 p.431)*.
> - **2** — only 1 of 3–5 vocabulary elements (radius, accent, card style, type scale, copy tone) is shared across screens; the rest vary *(About Face p.431)*.
> - **3** — 2 of 4 personality axes (typeface/color/radius/tone) are internally consistent, 2 are not *(Refactoring UI — Coherent personality pp.313-320)*.
> - **4** — 3 of 4 axes internally consistent, one still drifting (commonly copy tone, least visually obvious) *(Refactoring UI p.316)*.
> - **5 — THRESHOLD:** a reviewer unfamiliar with the system, shown 3 unrelated screens, names a consistent set of 3–5 recurring visual words *(About Face p.431 — the book's stated test)*.
> - **6** — exactly one radius convention (square OR rounded) across the interface *(Refactoring UI p.20)*.
> - **7** — all 3–5 named words are consistent AND consistently applied across every screen sampled (not just the 3 tested), no screen the odd one out *(About Face p.431)*.
> - **8** — all four personality axes internally consistent across the product, and the chosen direction plausibly matches the stated brand goal *(Refactoring UI pp.313-320)*.
> - **9** — the reviewer correctly PREDICTS a 4th, unseen screen's styling in advance from the named words *(About Face p.431 — the ✓ prediction standard)*.
> - **10** — matches the ✓ state fully: one radius scale everywhere, one consistent copy register, color and typeface both deliberately chosen and consistently applied, reinforcing a single coherent personality end to end *(Refactoring UI pp.20-26, 313-320; About Face p.431)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Refactoring UI: medium; About Face: med-high (leans high at whole-product scale — noted, majority med for a per-surface review).

### XCON-3 — Small-rule-set repetition is the designed-vs-assembled tell
**Rule.** "Designed" shows as repetition of a constrained set (spacing increments, palette, radii, type steps) across the WHOLE surface; one beautiful component beside a default-styled one reads assembled even when each passes alone. A component keeps few variants: at most 4, and a further variant needs a job no other variant does.
**Grounding.**
- *Designing Interfaces* (pp.216–217). Its spacing-audit framing (Ch.5 argument, p.493 area): values clustering on a repeated scale = designed; scattered ad hoc = assembled regardless of individual component quality — the mechanism for "designed vs assembled" is repetition of a constrained visual system, not any single nice element.
- *About Face* (Ch17, p.423). Mechanism: near-identical-but-not-identical values read as unintentional sloppiness even when each instance looks acceptable alone.
- *Refactoring UI* (pp.70–74, also 28–32), p.71; rule of thumb, p.72. Mechanism: pre-defined scales exist precisely to force this repetition and kill imperceptible distinctions.
**Objective test.** Sample ≥10 padding/margin values, all radii, all type sizes, all colors per screen: each clusters on the defined scale (e.g. 4/8/16/24px); ad-hoc values (11/17/9px), adjacent scale steps differing by <25% (type sizes are judged as TYPE-1 judges them `[derived]`: the step is measured between the sizes in use on the surface, a defined type scale may hold closer steps at its small end, and an app screen takes 20% with its one defined close pair), near-duplicate colors doing one job, or browser-default controls beside styled ones = assembled. The rungs below read "the 25% threshold" with this reading. Count the variants of each component across the pages of the product: more than 4 with overlapping looks = flag.
**✗ WRONG.** A custom toggle beside an unstyled default dropdown with improvised 11px/17px padding between them — each element acceptable, the surface a patchwork. Twelve button variants, several of them near twins.
**✓ RIGHT.** Every control on the same spacing scale, radius, and palette — one deliberate system; the toggle and dropdown are visibly siblings. Four button variants: primary, secondary, link and danger.
**Crop.** DI-06 (Fig. 4-8 gridless vs gridded, pp.216–217), RU-03 (pp.70–74 spacing-scale bar chart).
**Score (0–10).**
> - **0** — major block edges scattered across many one-off x-coordinates (12/18/15/22px picked by eye), no discernible grid; adjacent scale values differ by <10% with no relationship between them *(source: Designing Interfaces — grid pp.216-217/52-59; Refactoring UI — non-linear scales pp.70-74/79-85)*.
> - **2** — a grid loosely followed for some elements but broken by ≥30% of blocks; some scale steps meet the 25% threshold, others (especially at the small end) don't *(Designing Interfaces pp.216-217; Refactoring UI p.72 "no two values... closer than about 25%")*.
> - **3** — a near-duplicate value serving one functional role exists (two non-identical values within 20% doing the same job) *(About Face p.423)*.
> - **4** — a browser-default control renders beside a custom-styled one, but only in a secondary/low-traffic region *[derived — the principle's own ✗ patchwork case, scoped to severity by traffic]*.
> - **5 — THRESHOLD:** distinct major-block edge x-values on the page ≤4–6 (a real grid system in use); every adjacent spacing/type-scale step ≥~25% apart (type sizes as the test reads them: TYPE-1 `[derived]`) *(Designing Interfaces pp.216-217; Refactoring UI p.72)*.
> - **6** — both the radius set and the type-size set are each closed (every observed value is a member of one defined scale) *(Refactoring UI p.20/pp.313-320 — one radius convention; #9 scale-membership mechanism)*.
> - **7** — margins and gutters are visually distinct and consistently sized (e.g. one 8px-unit scale) across all page regions; the scale is deliberate and sufficiently dense (~10+ steps) *(Designing Interfaces pp.216-217; Refactoring UI p.72 "a deliberate, sufficiently-dense scale")*.
> - **8** — zero near-duplicate values for one job anywhere on the surface *(About Face p.423 — "make that spacing exactly the same")*.
> - **9** — no default/styled patchwork anywhere, even in secondary regions; grid holds across MULTIPLE pages in the product, not just one screen *(Designing Interfaces pp.216-217 — cross-page harmony)*.
> - **10** — matches the ✓ examples fully: one deliberate spacing/radius/palette system with zero one-off values, verified across ≥2 pages *(Refactoring UI pp.70-74; Designing Interfaces pp.216-219)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — Designing Interfaces (grid; spacing-audit): high; Refactoring UI (scales): high; About Face (unnecessary variation): med — majority high, AF dissent noted.

### XCON-4 — Consistency without rigidity; diverge in the spirit
**Rule.** Obey standards and the product's own idioms unless a truly superior alternative exists; when diverging, honor the spirit of the pattern — and when clarity and consistency genuinely conflict, clarity wins, stated as an explicit tradeoff.
**Grounding.**
- *About Face* (Ch17, pp.430–431).; "Consistency doesn't imply rigidity." The book's own case: PowerPoint forced into Word/Excel's menu structure gains little and loses ease of use, because the structure is alien to what users expect — yet PowerPoint rightly keeps its unique slide-sorter. Mechanism: blind conformity produces awkward interfaces; un-anchored novelty breaks learned expectations — the fix is judged divergence with a stated reason.
- *Don't Make Me Think* (p.56). Mechanism: consistency is valuable but subordinate — it exists to serve comprehension, not to override it.
- *Universal Principles* (p.56, note 1): quotes Emerson's line on foolish consistency in the margin — the book's own caveat against consistency for its own sake.
**Objective test.** Every divergence from platform convention or the product's own established pattern carries a one-line written rationale naming the concrete advantage; divergences with none on file = fail. Clarity-vs-consistency conflicts resolve via an explicit stated "clarity gain X / consistency cost Y" — never silently defaulted to "match the system" or "break the system".
**✗ WRONG.** A one-off left-aligned checkbox where every sibling screen uses right-aligned toggles, no reason on file; a destructive "Delete all" button forced system-grey "for consistency".
**✓ RIGHT.** The established toggle everywhere, or a documented "toggle can't express Off/Auto/On → dropdown"; "Delete all" deliberately rendered red — a stated clarity-over-consistency call about risk.
**Crop.** none.
**Score (0–10).**
> - **0** — a control diverges from platform or the product's own established pattern for the same job with zero documented rationale; AND a clarity-critical signal (destructive action) is forced into system-wide consistency with no acknowledgment of the cost *(source: About Face — Consistency Ch.17 p.430-431; Don't Make Me Think — Clarity trumps consistency p.56, p.81-89)*.
> - **2** — a divergence exists with a rationale, but it doesn't cite a genuine functional advantage (just preference/deadline) *(About Face p.430-431)*.
> - **3** — a clarity-vs-consistency conflict wasn't noticed/considered at all — outcome may accidentally be fine, but no reasoning trail exists *(Don't Make Me Think p.56)*.
> - **4** — the conflict is noticed and a choice is made, but the tradeoff isn't stated/documented anywhere *(Don't Make Me Think p.56)*.
> - **5 — THRESHOLD:** every divergence from convention has a written one-line rationale citing a specific advantage *(About Face p.430-431 — the book's own bar)*.
> - **6** — the tradeoff is stated and the choice reasonably favors clarity where it matters, with only minor unexplained residue elsewhere *(Don't Make Me Think p.56)*.
> - **7** — no unjustified divergences AND at least one divergence is a clear case of "truly superior alternative" correctly applied *(About Face p.431 — dropdown replacing a toggle that can't express tri-state)*.
> - **8** — every destructive/high-risk action keeps a visually distinctive treatment even against system uniformity *[derived — converges Don't Make Me Think's "Delete all" case with About Face's "obey standards unless truly superior" caveat]*.
> - **9** — consistent with established convention everywhere it should be, with occasional, well-reasoned, clearly-labeled departures that don't fight the user's mental model *(About Face p.431 — PowerPoint's slide-sorter case)*.
> - **10** — every clarity-vs-consistency conflict is explicitly reasoned and resolved in clarity's favor where it counts, zero silent defaults either way *(Don't Make Me Think p.56 — the red "Delete all" ✓ case)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — About Face: med; Don't Make Me Think (clarity trumps consistency): med.

### XCON-5 — Almost-consistent is worse than clearly different (uncanny valley)
**Rule.** A component ALMOST matching the system — near-radius, near-color, familiar-but-tweaked — reads as more wrong than a clearly distinct one; fix by full consistency or deliberate, obvious difference, never "almost".
**Grounding.**
- *Universal Principles* (p.242). Contributing conditions listed directly: odd facial proportions, asymmetry, unusual eye movement and unnatural skin each trigger the uncanny valley. Mechanism (via the book's own consistency cross-link): small deviations in proportion or subtle properties are sufficient triggers — so a partially-applied design system is not "a little off", it reads BROKEN, more wrong than an obviously different treatment; the two stable states are identical or clearly distinct.
**Objective test.** Token-diff a new component against the system across every axis — spacing, color tokens, radius, type scale, motion curves: the result must be 100% match, or a deliberately distinct, documented, visibly different treatment. 1–2 near-miss properties (e.g. matched colors but a subtly different radius) = the uncanny zone, fail.
**✗ WRONG.** New feature buttons use the exact system colors and spacing but a subtly different radius and shadow — users can't say what's wrong, only that it feels broken.
**✓ RIGHT.** Radius and shadow matched exactly to the system tokens; or the feature visibly restyled as a distinct, labeled treatment nobody mistakes for the standard one.
**Crop.** UP-12 (Universal Principles p.242 uncanny-valley curve).
**Score (0–10).**
> - **0** — a component claims to match an existing design system but deviates on 1-2 properties (corner-radius, shadow) while matching everything else — reads as "broken," not intentional *(source: Universal Principles — Uncanny Valley p.242)*.
> - **2** — the deviation is reduced to a single subtle property but still triggers an "almost right" perception on close inspection *(Universal Principles p.242)*.
> - **3** — only a partial/spot-check audit exists, not a full token diff across all six axes *[derived — from the principle's own Measure: "audit every token... count partial/near-match deviations"]*.
> - **4** — a deliberately distinct component exists but is visibly different yet undocumented/unlabeled *[derived — from the principle's own ✓ case requiring a "clearly-marked" distinct treatment]*.
> - **5 — THRESHOLD:** the component is either 100% consistent with the system's tokens (spacing/color/type/motion) OR deliberately, visibly styled as a distinct treatment (e.g. clearly-marked beta) — never "almost the same" *(Universal Principles p.242)*.
> - **6** — a full side-by-side token audit is performed across ALL six axes {spacing, color, radius, type, shadow, motion}, not spot-checked *(Universal Principles p.242 — the book's own Measure)*.
> - **7** — threshold met and verified via that full audit, with recorded values per component on every axis *(Universal Principles p.242)*.
> - **8** — any deliberately distinct component differs on ≥2 axes at a clearly visible magnitude AND is documented/labeled as distinct *(Universal Principles p.242 — mechanism of the ✓ case)*.
> - **9** — zero "almost right" components found across a full audit of the surface *(Universal Principles p.242)*.
> - **10** — matches the book's own standard exactly: full consistency or an unmistakably distinct, intentional treatment, with zero "almost right" components found anywhere on the audited surface *(Universal Principles p.242)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Universal Principles: med.

### XCON-6 — Interaction continuity: name-match and landing contracts
**Rule.** What you click matches where you land (link label ≈ destination heading); deep entries (notification, search, shared link) land on the specific target, never a generic top screen. Consistency includes behavior across time, not just style across space. One action keeps one wording wherever it appears, and one destination keeps one label. The address holds the state of the view (NAV-6).
**Grounding.**
- *Don't Make Me Think* (p.106). Mechanism: each mismatch is a micro-doubt tax that compounds into distrust.
- *Don't Make Me Think* (p.185). Mechanism: a generic landing converts a completed navigation into a fresh search the user never asked for.
**Objective test.** Click-test every primary nav/CTA label against the destination H1/page title using string similarity: flag any pair with <70% token overlap that lacks an obviously-equivalent phrasing (Krug's own tolerated case: "Gifts for Him" → "Gifts for Men"). Separately, verify every external entry point (email link, push notification, shared URL, search-result link) resolves to the specific referenced content; any landing on Home/a generic feed instead = fail, zero tolerance. Group the links of the product by their target: each group carries one label string. On a showcase page, the main action keeps one wording. Its label stands only in the header, the hero, the closing band and the phone action bar. `[derived]` Set a filter, then copy the address into a new tab, reload and go Back: each returns the same view (NAV-6).
**✗ WRONG.** Nav "Pricing" → H1 "Plans & Packages" with no echo of "Pricing" above the fold; a "Your order has shipped" notification opening the generic home feed, leaving the user to find the order. "Get started", "Start free" and "Try it" all lead to the one sign-up.
**✓ RIGHT.** "Pricing" → "Pricing"; the notification opens that order's tracking detail screen directly. "Start free" is the one label of the sign-up, wherever it appears.
**Crop.** none (prose-only, pp.106/185).
**Score (0–10).**
> - **0** — a nav label and its destination's H1 share no discernible relationship, with no visual echo anywhere above the fold; AND/OR an entry point lands on a generic home/feed, forcing the user to re-navigate manually *(source: Don't Make Me Think — name-match p.106, deep-link integrity p.185)*.
> - **2** — token overlap is <70% and the mismatch is not an obviously-equivalent reworking *(Don't Make Me Think p.106)*.
> - **3** — an entry point lands closer to the target (the right section) but not the specific item, still requiring extra navigation *(Don't Make Me Think p.185)*.
> - **4** — token overlap is borderline (~60–70%) or the relationship is inferable but requires a beat of thought *(Don't Make Me Think p.106)*.
> - **5 — THRESHOLD:** token overlap ≥70% (an accepted equivalent phrasing counts — "Gifts for Him" → "Gifts for Men"); an entry point lands on the correct content though it may drop context (right order, wrong tab) *(Don't Make Me Think p.106, p.185)*.
> - **6** — wherever label and H1 differ, the clicked word appears somewhere above the fold on the destination *(Don't Make Me Think p.106 — "implicit social contract")*.
> - **7** — every deep entry point lands on the exact referenced content with only cosmetic loss of context *(Don't Make Me Think p.185)*.
> - **8** — the same label leads to the same destination everywhere it appears, and one destination carries one label, zero exceptions *[derived — the name-match contract applied product-wide per Don't Make Me Think p.106]*.
> - **9** — label and destination H1 match exactly or near-exactly with zero ambiguity across the primary nav *(Don't Make Me Think p.106 — the ✓ "Pricing"→"Pricing" case)*.
> - **10** — every external entry point (email link, push notification, shared URL, search result) lands precisely on the referenced content in full context, zero extra navigation required, anywhere on the product *(Don't Make Me Think p.185 — "Zero tolerance")*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Don't Make Me Think: deep-link integrity high ("zero tolerance"), name-match med — split within the source noted; the zero-tolerance half carries the majority of the principle's points, so high.

### XCON-7 — Persistent chrome is a stability promise
**Rule.** Global navigation (site ID, sections, ≤5 utilities, search) appears in the same place, style, and item set on every screen (focused task flows — checkout, registration — excepted). Help, contact and chat stand in the same order on every page that shows them (addyosmani/web-quality-skills, MIT).
**Grounding.**
- *Don't Make Me Think* (p.97, p.101): Site ID, Sections, Utilities, Search — with the constraint: the persistent navigation fits only four or five utilities, the ones needed most; more get lost in the crowd. Mechanism: navigation that stays put on every page is what lets users stop re-orienting; crowding utilities destroys the very findability the chrome exists to provide.
**Objective test.** Diff the nav's item set, position, and styling across ≥5 representative pages (excluding declared checkout/registration exceptions): zero unexplained differences allowed; count of persistent utility items ≤5.
**✗ WRONG.** 8 utilities on the home page, 5 different ones on the product page, the logo migrating from left to center between sections.
**✓ RIGHT.** Identical nav — same items, same positions, same styling — on every non-checkout page; ≤5 utilities, the rest tucked behind an account/More entry.
**Crop.** KR-04 (Ch.6 persistent-navigation anatomy diagram, "XYZ Corp." Site ID / Utilities / Sections / Subsections, p.97 area).
**Score (0–10).**
> - **0** — nav item set, position, or styling changes substantially across pages with no declared exception (logo migrating, item count/set differing) *(source: Don't Make Me Think p.97, p.101)*.
> - **2** — nav is mostly stable but ≥2 unexplained differences exist across a 5-page sample *(Don't Make Me Think p.97, p.101)*.
> - **3** — more than 5 persistent utility items crowd the chrome *(Don't Make Me Think p.101)*.
> - **4** — nav stable in position and core sections, but 1 unexplained utility-item or styling difference remains *(Don't Make Me Think p.97, p.101)*.
> - **5 — THRESHOLD:** utility items ≤5; nav stable in position and core sections across the sample *(Don't Make Me Think p.101)*.
> - **6** — all four required elements — Site ID, Sections, Utilities, Search — present in the chrome on every sampled page *(Don't Make Me Think p.97 — persistent-navigation anatomy)*.
> - **7** — nav identical across all sampled pages except declared exceptions (checkout/registration), utility count ≤5 *(Don't Make Me Think p.97, p.101)*.
> - **8** — chrome is dropped only on declared focused flows, which still retain the Site ID *[derived — from the principle's own exception framing]*.
> - **9** — zero unexplained differences across any sampled page, utility items clearly the most-needed ones *(Don't Make Me Think p.97, p.101)*.
> - **10** — matches the ✓ case exactly: identical nav — same items, positions, styling — on every non-checkout page, ≤5 utilities, the rest tucked behind an account/More entry *(Don't Make Me Think p.97, p.101)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Don't Make Me Think: high (page-diff measurable, high blast radius).

### XCON-8 — Depth doesn't decay; output stays conservative
**Rule.** The visual system, spacing, and indicator logic established at nav level 1 persists into levels 2–3+ (where systems usually go ad hoc); and the product's own OUTPUT (formats, ordering, phrasing, layout) stays reliable and consistent while INPUT tolerance stays liberal. The same holds for every deeper surface `[derived]`: a side panel, a drawer, a detail view, a modal or a settings page is drawn with the care of the main page, in the same type scale, spacing, states and finish, with real content.
**Grounding.**
- *Don't Make Me Think* (p.104). Krug's cited reasons: designers run out of time on levels 1–2 and stakeholders under-invest — yet users spend as much time on lower-level pages as at the top. Mechanism: effort is allocated by org attention, but user exposure is flat across depth — so decay at depth hits users exactly as often as the polished top.
- *Laws of UX* (Postel, p.53–54). Mechanism: the conservative half is an output-consistency mandate — the system's own emissions (formats, orderings, generated layouts) must be dependable precisely so that variability can be absorbed on the input side.
**Objective test.** Compare spacing unit, indicator style, and grouping logic at nav level 1 vs the deepest level: same tokens; any one-off pattern appearing only at depth = fail. Product outputs (dates, currency, orderings, generated layouts) byte-consistent across every surface that emits them — diff exported/rendered values across screens; >1 format for the same datum = fail. `[derived]` Open the deepest surfaces a task reaches (a side panel, a drawer, a detail view, a modal, a settings page): each uses the tokens of the main page and shows its states with real content; a deeper surface that looks default-styled or unfinished beside the main page = fail.
**✗ WRONG.** Level-1 tabs with a clean active underline; level-3 an unstyled bullet list with no active state; export dates formatted three ways ("2026-07-24", "Jul 24", "24/07/26") across three screens; a polished dashboard whose row panel is a grey box of default-styled fields.
**✓ RIGHT.** Level-3 reuses the level-1 treatment one indent deeper — same tokens, same active-state grammar; one date format everywhere the product emits one; the row panel carries the same type, spacing, states and finish as the dashboard it opens from.
**Crop.** none.
**Score (0–10).**
> - **0** — the deepest level abandons the level-1 system entirely (unstyled bullet list, no active-state indicator at all); AND/OR product outputs (dates, currency, orderings) render in ≥3 different formats across the surfaces that emit them *(source: Don't Make Me Think — multi-level nav p.104; Laws of UX — Postel's Law p.53-54 "be conservative in what you do" [derived] extended to output-format consistency)*.
> - **2** — the deepest level uses some structure but a materially different visual language (different spacing unit, no active-state at all) *(Don't Make Me Think p.104)*.
> - **3** — exactly one emitted datum has two competing formats across surfaces *[derived — Postel's output-conservatism mechanism, p.53-54]*.
> - **4** — the deepest level has an active-state indicator and consistent spacing, but introduces ≥1 one-off pattern not used at level 1 *(Don't Make Me Think p.104)*.
> - **5 — THRESHOLD:** the deepest level matches level-1 tokens closely, with only minor cosmetic drift; exactly one format per emitted datum, product-wide *(Don't Make Me Think p.104; [derived] Postel's Law p.53-54)*.
> - **6** — the same active-state indicator grammar is present at every level, on the same channels as level 1 *(Don't Make Me Think p.104 — "same underline/bold treatment, one indent deeper")*.
> - **7** — exports/generated layouts diffed across emitting surfaces show the same structure with only minor styling drift *[derived — Postel's conservative-output mechanism applied to generated artifacts]*.
> - **8** — the deepest level uses identical design tokens (spacing, indicator style, grouping logic) as level 1, just nested deeper *(Don't Make Me Think p.104 — the book's own ✓ standard)*; every deeper surface (panel, drawer, detail view, modal, settings page) is drawn with the tokens and the finish of the main page *([derived])*.
> - **9** — exports/generated layouts are byte/structure-identical across all emitting surfaces *[derived — strict form of Postel's conservative-output mandate, p.53-54]*.
> - **10** — matches the ✓ case fully: level-3 reuses the level-1 treatment one indent deeper with zero one-off patterns, and one format holds everywhere the product emits a given datum, verified across every level and every emitting surface *(Don't Make Me Think p.104; Laws of UX p.53-54 [derived])*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Don't Make Me Think (multi-level rigor): med; Laws of UX (Postel): high, but its high rating is grounded chiefly in the input/forms half, which lives in FORM-1/3 — majority med for the output/depth half here, split noted.

### XCON-9 — New-surface intake rule [derived]
**Rule.** Any NEW element/surface starts from the app's existing vocabulary — read the sibling screens first, reuse their tokens/components/behaviors, then craft within that envelope. "Crafted" and "native" are simultaneous: an improvement ignoring the household style is a pillar-4 regression even when beautiful in isolation; and an improvement applied to one surface without its siblings creates the divergence XCON-1 forbids.
**Grounding.**
- *About Face* (Ch17, pp.430–431).; "Consistency doesn't imply rigidity" — the internal standard is the default envelope, divergence only in spirit and with a reason.
- *Designing Interfaces* (pp.216–218): grid + similarity — "the layout will have visual consistency and balance"; same-type things get "an identical (and distinctive) graphic treatment" — the repeated small rule-set IS what a new surface must be assembled from.
- *Universal Principles* (p.242): forms "very close but not identical" to the familiar turn "distinctly unappealing" — partial adoption of the house style lands the new surface in the uncanny zone, not the crafted zone.
- Convergence: no single book frames the intake procedure, but all three entail it — the existing vocabulary is the standard to obey (About Face), the rule-set to repeat (Designing Interfaces), and the thing you must match fully or diverge from visibly (Universal Principles).
**Objective test.** Before a new surface's first unit: the token/component inventory of ≥2 sibling screens is extracted and cited; the new surface's tokens diff clean against it (the XCON-5 100%-or-deliberately-distinct test); any improvement introduced (a better popover, a new chip style) is either propagated to all surfaces sharing the role in the same change or logged as an approved, written staged migration.
**✗ WRONG.** A new tab built in a visibly different idiom than its neighbors — new radius, new spacing, new control styles; a redesigned marker style shipped on one canvas while sibling canvases keep the old one, with no migration plan.
**✓ RIGHT.** The new tab assembled from the app's own components and tokens, with craft spent inside that envelope; the improved marker rolled out to every canvas in the same change, or its staged rollout explicitly approved and logged.
**Crop.** none (procedure).
**Score (0–10).** [derived — rungs built from this entry's own Objective test, converging the three books named in its Grounding]
> - **0** — the new surface is built in a visibly different idiom than its neighbors (new radius, spacing, control styles), with no sibling inventory taken *[derived — About Face p.430 "obey standards" violated at the first step; Designing Interfaces grid/similarity absent, pp.216-218]*.
> - **2** — a token/component inventory exists from only one sibling screen, not the required ≥2 *[derived — from this entry's own Objective test]*.
> - **3** — ≥2 near-miss axes surface when the new surface is token-diffed against the inventory *(Universal Principles — Uncanny Valley p.242, applied to the new-surface case)*.
> - **4** — ≥1 newly-invented control duplicates a role an existing component already serves *(Designing Interfaces — Gestalt Similarity p.218)*.
> - **5 — THRESHOLD:** a token/component inventory of ≥2 sibling screens is extracted and cited before the new surface's first unit *[derived — from this entry's Objective test, converging About Face p.430-431, Designing Interfaces pp.216-218, Universal Principles p.242]*.
> - **6** — exactly one near-miss axis when the new surface is diffed against the inventory *(Universal Principles p.242)*.
> - **7** — every recurring role on the new surface uses the app's existing components *(Designing Interfaces p.218)*.
> - **8** — the new surface is a 100% token match against the inventory, or a deliberately distinct, documented treatment *(Universal Principles p.242 — the ✓ standard)*.
> - **9** — any improved treatment introduced (better popover, new chip style) is propagated to all surfaces sharing the role in the same change, or a written staged migration exists and is approved/logged *(About Face p.430-431 — "truly superior alternative" correctly applied and documented)*.
> - **10** — matches the ✓ case fully: the new surface is assembled entirely from the app's own components and tokens, craft spent inside that envelope, and any improvement is rolled out product-wide or explicitly staged/approved *[derived — convergence of About Face pp.430-431, Designing Interfaces pp.216-218, Universal Principles p.242]*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — derived: constituents rate About Face (standards/rigidity) med, Universal Principles (uncanny) med, Designing Interfaces (similarity/grid) high — majority med.

---

## Scoring-conversion notes — cross-book observable-definition conflicts
1. **Near-duplicate threshold (XCON-3).** About Face's expert defines a near-duplicate as two non-identical values for one role within **20%** of each other; Refactoring UI's expert anchors the minimum legitimate separation of adjacent *scale steps* at **≥25%** (with <10% as the 0-band). The two thresholds measure different objects (role-duplicates vs scale-step spacing) and are kept on separate criteria (C3 vs C1/C2), but reviewers should note the 20–25% band is contested territory between the books.
2. **Weight splits (noted in the Weight lines).** XCON-2: About Face med-high vs Refactoring UI medium → med. XCON-3: About Face med vs Designing Interfaces/Refactoring UI high → high. XCON-6: name-match med vs deep-link high (same source book, two entries) → high. XCON-8: Krug med vs Postel high (Postel's high is grounded in the input half, filed under FORM-1/3) → med.
No other genuine observable-definition conflicts found: the books' tests for consistency, design language, uncanny near-match, nav diffing, and landing contracts are complementary rather than contradictory.
