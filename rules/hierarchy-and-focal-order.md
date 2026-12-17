# Hierarchy & Focal Order

One obvious entry point, a deliberate ranking for everything else. Hierarchy is the strongest "designed vs assembled" lever. Pillars: 1, 2, 3.

---

### HIER-1 — Not all elements are equal
**Rule.** Deliberately over-emphasize what matters most and de-emphasize everything else; visual prominence must MATCH informational importance. On an app screen `[derived]`: the levels follow the product's priority: first the one fact the user needs now, then the action available next, then the context that changes the decision.
**Grounding.**
- Refactoring UI, p.36, p.37
- Designing Interfaces, p.210; demonstrated with bare rectangles, p.210, Fig 4-1. Its four independent levers are size, position, density, and background contrast (pp.211–214), p.214.
- Don't Make Me Think, pp.55–56, p.58
- About Face lists "Weak visual hierarchy" among its named forms of visual noise (Ch17, p.423).

Mechanism: hierarchy alone — independent of palette, typeface, or layout — is what reads as "designed"; without it the user falls back on slowly scanning the page for telling words (Krug, p.58).
**Objective test.** (a) Rank every element by task/business importance (1=highest) and separately by visual weight (size × contrast × position); the two rankings' correlation must be strongly positive — any importance-1 element at visual-rank-3+ is a hierarchy defect. (b) Squint/blur test — reduce the screen to grayscale blobs (blur removes text legibility, keeps size/position/contrast): the single largest, highest-contrast, most isolated blob must be the primary content or CTA; if a decorative or secondary element (ad banner, footer, background image) wins, hierarchy is broken. (c) Count elements sharing the SAME font-weight+color+size combination that are semantically NOT equal in importance — target 0; a screen where ≥5 distinct data points all render at identical weight/size/color fails. (d) For any two elements intended to read as different importance, at least one of {size ratio ≥1.5×, distinct background/contrast treatment, denser grouping+isolation, top-left-quadrant position} must differ; equal on all four = indistinguishable to the squint test = fail. (e) `[derived]` One peak: one primary element, 2 to 3 secondary, the rest muted. The one number or fact the user came for stands in the first view and is never buried under rows of secondary detail. A screen where everything is small and light has no anchor = fail; a screen where everything is louder = fail (HIER-8).
**✗ WRONG.** An invoice screen renders "Amount Due" and the internal reference ID side by side in the same 14px grey; a full top nav, tab row, and every table cell share that same undifferentiated weight; the blur test lands on a bright ad banner instead of the balance. The eye has no entry point — it reads as a database dump.
**✓ RIGHT.** "Amount Due: $1,240.00" at 32px semibold in the primary text color (ink) inside a summary panel one neutral grey step off the page; reference ID 12px grey beneath; secondary table columns in smaller grey type, gains and losses in ink with their sign, the one overdue amount in the alert colour beside the word "Overdue", the accent kept off it, since a late amount is a state. Same colors, same font, same structure — only the weighting changed — and the blur test lands on the amount first.
**Crop.** RU-01, DI-02.
**Score — grounded ladder (0→10)**
- **0** — ≥5 semantically-unequal data points render at identical weight+size+color AND the blur/grayscale test is won by a decorative or secondary element (banner, footer, background image) — a database-dump read with no entry point *(source: Refactoring UI p.36–37; Designing Interfaces p.210 Fig 4-19; Don't Make Me Think pp.55–56)*.
- **2** — some hierarchy attempted but 2–4 equal-treatment collisions of unequal elements remain; the blur test is ambiguous between primary content and 1–2 secondary elements *(source: Refactoring UI p.37; Designing Interfaces p.210)*.
- **3** — primary content wins the blur test but only barely, and ≥1 importance-1 element is still out-weighed by a lower-importance element *(source: Don't Make Me Think pp.55–58; Designing Interfaces p.210)*.
- **4** — every importance-1 element is visually heaviest; ≤1 equal-treatment collision remains *(source: Don't Make Me Think pp.55–56; Refactoring UI p.36)*.
- **5 — THRESHOLD** — 0 semantically-unequal elements share weight+size+color; the primary content/CTA is unambiguously the single largest, highest-contrast, most isolated blob under blur; every pair of unequal elements differs on ≥1 of {size ≥1.5×, background/contrast, density+isolation, position} *(source: Refactoring UI p.36; Designing Interfaces pp.210–214 Fig 4-1; Don't Make Me Think p.55)*.
- **6** — a clear secondary tier is legible below the primary — 2–3 hierarchy levels rankable under blur *(source: Designing Interfaces pp.211–214)*.
- **7** — full primary/secondary/tertiary tiering with adjacent tiers differing on ≥2 independent levers (size, weight/contrast, background, grouping/position) *(source: Refactoring UI p.37; Designing Interfaces pp.211–214)*.
- **8** — + every de-emphasized text element stays legible — secondary data recedes without dropping below the legibility floor (≥4.5:1, or ≥3:1 for large text) *(source: Refactoring UI p.37 "recedes without becoming illegible")* `[derived: Refactoring UI + WCAG operationalization of the floor]`.
- **9** — + grouping and nesting visibly mirror every logical relationship; importance ranking and visual-weight ranking correlate near-perfectly across the whole surface *(source: Don't Make Me Think pp.55–56 traits 2–3)*.
- **10** — full graduated hierarchy reads instantly with zero re-scanning; de-emphasis deliberate and confident end-to-end — the books' own dashboard-fix standard at top-1% execution *(source: Refactoring UI p.37; Designing Interfaces p.210; Don't Make Me Think p.58)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface.
**Weight.** high (Refactoring UI, Designing Interfaces, and Krug all rank it high — "the most effective tool" / "the umbrella principle"; unanimous).

### HIER-2 — Weight/color before size as the emphasis lever
**Rule.** Size-only hierarchy yields oversized primary and illegible secondary text; use font-weight and color/contrast as the main levers. On an app screen `[derived]`: the levers are weight (the weights of TYPE-1), the grey tier of a text, size by the ratios of the same rule, and space; never hue.
**Grounding.** Refactoring UI, p.38 The fix, pp.38–39. Mechanism: two weights (400/700) plus two greys give four distinguishable emphasis levels at moderate, legible sizes — the book's worked example replaces a 30/24/14px all-regular ladder with exactly that system.
**Objective test.** On a single card/component, compute the ratio of largest to smallest font-size in use. A ratio > ~2.1:1 (e.g. 30px vs 14px on one card) driven purely by size (all weights = 400) is flagged; weight/color should carry the differentiation instead, compressing the size ratio toward ~1.3–1.5:1. Companion check: a card using >2 font weights or >2 grey shades for text hierarchy has over-fragmented the system (on an app screen the bound is the three weights of TYPE-1 `[derived]`). On an app screen `[derived]` the size ratio of this test is measured between the body text, the labels and the titles of one card: the page title, the figure of a tile and the one leading figure of a screen take their ratios to the body from TYPE-1 and stand outside it. The rungs below read "size ratio" with this reading.
**✗ WRONG.** A tour card sets the title at 30px/weight-400, the price at 24px/weight-400, and the disclaimer at 14px/weight-400 — one weight throughout, hierarchy done entirely through size, the small print near-unreadable.
**✓ RIGHT.** Title drops to 24px but goes bold and dark; price stays moderate but bolds; supporting text uses two greys at readable 16–18px instead of shrinking. Two colors, two weights — dark+bold for primary, grey+regular for secondary/tertiary — replace the size gymnastics.
**Crop.** RU-12.
**Score — grounded ladder (0→10)**
- **0** — hierarchy done entirely through font-size at a single weight (400) with a largest/smallest ratio >2.5:1 on one component, small text near-illegible *(source: Refactoring UI p.38, the 30/24/14px all-regular tour card)*.
- **2** — size still the dominant lever; ratio 2.1–2.5:1 with weight/color barely used *(source: Refactoring UI p.38)*.
- **4** — one non-size lever introduced (≥2 weights OR ≥2 text colors) but the size ratio still exceeds ~2.1:1 *(source: Refactoring UI pp.38–39)*.
- **5 — THRESHOLD** — size ratio ≤~2.1:1 AND at least one non-size lever (≥2 weights or ≥2 text greys) carries the differentiation — the flag in the objective test no longer fires *(source: Refactoring UI p.38)*.
- **6** — BOTH weight and color levers in use — primary bold+dark, secondary grey — independent of size *(source: Refactoring UI pp.38–39)*.
- **7** — size ratio compressed toward ~1.3–1.5:1 with all tiers still distinguishable *(source: Refactoring UI pp.38–39 worked example)*.
- **8** — + smallest running (non-caption) text ≥16px (on an app screen the floors of TYPE-1 `[derived]`), comfortably readable — de-emphasis never achieved by shrinking *(source: Refactoring UI p.38 "secondary content that's too small")*.
- **9** — + no fragmentation: ≤2 font weights AND ≤2 grey shades carry the whole text hierarchy (the two-weights + two-greys four-level system); on an app screen the bound of weights is the three of TYPE-1 (400, 500 and 600), never 700 or 800, the Chinese, Japanese and Korean headings of TYPE-1 apart; a weight range the design record picks in TYPE-1 (Light, or Heavy with headings at 700) holds in place of these three `[derived]` *(source: Refactoring UI p.39 mechanism)*.
- **10** — the ✓ card in full: dark+bold primary, two distinct greys at readable sizes for secondary/tertiary, no size-only crutch anywhere on the component *(source: Refactoring UI pp.38–39)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (Refactoring UI: a very common failure mode; directly determines legibility of secondary content).

### HIER-3 — Emphasize by de-emphasizing
**Rule.** When an element won't "pop" however hard it's pushed, soften what competes with it instead.
**Grounding.** Refactoring UI, p.46. Mechanism: an accent-colored active nav item still loses against equally high-contrast siblings — the accent adds nothing while every competitor stays loud; softening the INACTIVE items is what finally makes the active one read as selected. Same move at panel scale: a sidebar drops its own background color and sits directly on the page background, letting the main panel read as primary "without adding anything to it" (p.47).
**Objective test.** For an active/selected state not reading as such: measure the text contrast ratio of the active item vs its siblings against the shared background. If active and inactive contrast ratios are within ~1.0 of each other (e.g. both near 7:1 on white), color alone cannot win — de-emphasize siblings until their contrast drops meaningfully below the active item's (e.g. active ~9:1, inactive ~3:1). On an app screen `[derived]` the softened siblings stay text that is read: never under the third tier of COLOR-5; the book's lower ratios, here and in the rungs below, are read with this floor. Panel variant: two adjacent regions both carrying distinct background fills while one is meant to dominate = flag; remove the competitor's fill first.
**✗ WRONG.** Active "Orders" turns purple while "Dashboard," "Products," "Discounts" stay solid navy — all four labels high-contrast, nothing leads. A booking-flow sidebar gets its own solid background and fights the main content panel for attention.
**✓ RIGHT.** Inactive items drop to soft grey while "Orders" keeps full contrast and visibly leads; the sidebar loses its background and the main itinerary panel reads as primary with zero added emphasis.
**Crop.** RU-13.
**Score — grounded ladder (0→10)**
- **0** — the active/selected item and its siblings sit within ~1.0 contrast points of each other against the shared background (nothing reads as selected), and/or a competing region carries its own filled background while another is meant to dominate *(source: Refactoring UI pp.46–47, the purple-"Orders"-among-navy ✗)*.
- **2** — softening attempted but siblings remain ≥50% as prominent as the active item *(source: Refactoring UI p.46)*.
- **4** — a measurable but small gap (<~2.0 contrast points, e.g. ~7:1 vs ~5:1) — reads as selected but not decisively *(source: Refactoring UI p.46)*.
- **5 — THRESHOLD** — the active item's contrast measurably exceeds every sibling's AND exactly one item per nav/group renders at full (body-level+) contrast *(source: Refactoring UI p.46)*.
- **6** — + no adjacent region carries a competing background fill — a would-be-competing sidebar sits on the page background *(source: Refactoring UI p.47)*.
- **7** — contrast gap ≥3.0 points (e.g. active ~8:1 vs inactive ~4:1) *(source: Refactoring UI p.46)*.
- **8** — the selected state is achieved by SOFTENING siblings (siblings measurably below default body contrast), not by stacking extra emphasis on the active item *(source: Refactoring UI p.46 "de-emphasize the elements that are competing")*.
- **9** — the technique applied consistently at every scale it is needed on the surface (item-level and panel-level) `[derived: Refactoring UI pp.46–47, both worked scales]`.
- **10** — the ✓ state precisely: inactive items recede to soft grey (~3:1 in the book; a text that is read never under the third tier of COLOR-5 `[derived]`), active unambiguous at full contrast (~9:1), zero competing backgrounds anywhere in view *(source: Refactoring UI pp.46–47)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (Refactoring UI: high-value fix for a narrow but common failure — selected-state ambiguity).

### HIER-4 — Labels are a last resort
**Rule.** `Label: value` on every datum flattens hierarchy and reads as a database dump; drop the label where format/context communicates, fold it into the value as a phrase, or de-emphasize it — EXCEPT in dense scan-heavy views where the user hunts the label (then emphasize the label instead).
**Grounding.** Refactoring UI, p.48 The escape hatches in order of preference: infer from format/context (p.49); fold the label into the value — "12 left in stock" vs "In stock: 12" (p.49); or keep but visually de-emphasize the label so the data leads (p.51) — the heart-rate card shrinks/lightens "HEART RATE" while "82 BPM" stars. The exception is deliberate: in a spec/scan table the user is hunting FOR the label, so there the label is emphasized instead (p.51).
**Objective test.** Count literal `Label: Value` prefixes on one card/panel. If ≥3 fields use the equal-weight `Label: Value` pattern, each must take one of the three fixes (drop / fold-in / de-emphasize) — target 0 unresolved pairs — except in a technical-spec or scan-heavy table, where the label is deliberately emphasized instead.
**✗ WRONG.** A profile card reads "Name: … / Job Title: … / Email: … / Phone: …" — four labels, four values, all at the same weight, reading like a raw DB dump; an inventory card reads "In stock: 12".
**✓ RIGHT.** Labels dropped: name bold/dark, title in a supporting color, contact lines grey — the format alone (an @ sign, a phone pattern) identifies each; "In stock: 12" becomes "12 left in stock"; a metric card keeps but shrinks/lightens its label while the big bold value leads.
**Crop.** RU-14.
**Score — grounded ladder (0→10)**
- **0** — ≥3 fields on one card/panel use literal equal-weight `Label: Value` with none of the three fixes applied — the raw DB-dump profile card *(source: Refactoring UI p.48)*.
- **2** — 1–2 unresolved equal-weight `Label: Value` pairs remain where a fix was clearly available *(source: Refactoring UI pp.48–49)*.
- **4** — 0 unresolved pairs, but the fixes are rote — every label merely shrunk even where format/context could have communicated the value alone *(source: Refactoring UI pp.49–51)*.
- **5 — THRESHOLD** — 0 unresolved equal-weight pairs AND in every kept pair (outside scan tables) the value carries more visual weight than its label *(source: Refactoring UI pp.48, 51 heart-rate card)*.
- **6** — + no label dropped where the bare value is ambiguous without it — every drop is licensed by format/context (an @ sign, a phone pattern) *(source: Refactoring UI p.49)*.
- **7** — fixes matched to context in preference order: drop where format identifies, fold into a phrase ("12 left in stock") where phraseable, de-emphasize only otherwise *(source: Refactoring UI pp.49–51)*.
- **8** — + the exception handled: dense scan-heavy/spec views deliberately EMPHASIZE the label instead — zero view-type mismatches *(source: Refactoring UI p.51)*.
- **9** — the treatment consistent across every card/panel on the surface, not just the inspected one `[derived: Refactoring UI pp.48–51]`.
- **10** — the ✓ variety in full: each field gets the RIGHT one of the three fixes, never a rote default, with scan-context inversion where due *(source: Refactoring UI pp.49–51)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface.
**Weight.** med (Refactoring UI: strong "designed vs DB dump" signal, but narrower in scope than hierarchy/spacing).

### HIER-5 — Visual hierarchy ≠ semantic hierarchy
**Rule.** An `<h1>` need not be visually huge; section titles often act as small supportive labels while the content stars — and the page's most prominent text must be the content identifier, not chrome.
**Grounding.** Refactoring UI, p.55 Mechanism: browsers assign progressively smaller defaults h1→h6, tempting developers to over-size a title merely because of its tag. Don't Make Me Think supplies the complementary constraint: the page name must frame the page's unique content and match what the user clicked (Ch.6) — prominence goes to what identifies the content, not to structural chrome.
**Objective test.** For any page-section heading, measure its rendered font-size against the LARGEST font-size used in the content it introduces. A heading larger than the content's largest element purely because of its semantic tag (not a deliberate hierarchy decision) = flag; a label-class `<h1>` typically renders at or below body size (the book's own 24px→16px case) while keeping the tag for accessibility/SEO. A working screen opens on its facts `[derived]`: a welcome line, a headline sentence, a slogan, a motivational subheading or a summary banner with large numbers set above the content is chrome. A slogan, a motivational subheading and a summary banner with large numbers fail this test at any size; a welcome line or a headline sentence fails it at display size (beyond the ONE large item that TYPE-1 allows per app screen).
**✗ WRONG.** An account-settings page marks "Manage Account" as `<h1>` and lets the browser default apply 24px bold — dwarfing the tabs and form fields beneath, even though it's really just a page label, not the content. A dashboard that opens on a 40px welcome sentence above its tiles.
**✓ RIGHT.** The same `<h1>Manage Account</h1>` restyled to 16px — semantics intact for accessibility, but visually a supportive label; the tab bar and form content carry the page's actual visual weight. The dashboard opens on its figures and pictures; the page name is a 16px label.
**Crop.** RU-15.
**Score — grounded ladder (0→10)**
- **0** — a section heading renders larger than the largest element of the content it introduces purely by tag default, dwarfing the content — and/or chrome (nav item, section label, app name, a welcome line) is the page's most prominent text *(source: Refactoring UI p.55, the 24px "Manage Account" ✗; Don't Make Me Think Ch.6)*.
- **2** — heading mildly oversized by default (e.g. 20px over 18px content) — one flagged heading *(source: Refactoring UI p.55)*.
- **4** — no heading out-sizes its content, but the sizing reads accidental — no supportive "label" treatment (color/weight cue) anywhere *(source: Refactoring UI p.55)*.
- **5 — THRESHOLD** — zero headings sized by tag default above their content AND the page's visually most prominent text is the content identifier or primary datum, not chrome *(source: Refactoring UI p.55; Don't Make Me Think Ch.6 page-name framing)*.
- **6** — ≥half of label-like headings carry a deliberate supportive treatment (smaller/lighter; capitals are not the cue, see HIER-12) *(source: Refactoring UI p.55)*.
- **7** — ALL label-like headings deliberately restyled small/supportive (the book's 24px→16px case) while the content beneath carries the visual weight *(source: Refactoring UI p.55)*.
- **8–9** — + semantic tags kept and correctly ordered (h1→h6) with visual size set fully independently — no tag stripped/swapped to a div to shrink visuals, no tag chosen for its default size *(source: Refactoring UI p.55)*.
- **10** — the ✓ fix exactly: semantics intact for accessibility/SEO, visual hierarchy fully decoupled and set only where the actual hierarchy needs it, across the whole page *(source: Refactoring UI p.55)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** low (Refactoring UI rates it low-med: a narrow, single-pattern failure, easy to spot; rounded low as the least load-bearing of the cluster).

### HIER-6 — Balance weight and contrast (ink control)
**Rule.** Bold elements feel emphasized because they carry more "ink"; de-emphasize a heavy element by lowering contrast, not shrinking it; strengthen a faint thin element by widening it, not darkening it.
**Grounding.** Refactoring UI, p.56 — measured concretely: a bold "A" covers ~90px² vs ~50px² for the same regular-weight glyph. Consequence for icons, p.57 Borders escape the harsh/invisible dichotomy the same way in reverse: the book's fix keeps the soft color but widens 1px→2px rather than darkening (pp.58–59).
**Objective test.** Icon-beside-label: an icon that carries more ink than its label (a solid or filled icon) must have a color-contrast ratio against the background LOWER than the adjacent label's when the label is the primary element; an outline icon at the stroke of CRAFT-13 may share the colour of its text `[derived]`. Border fixes: prefer widening (1px→2px) over darkening the HSL lightness by more than ~10 points in one step. The grey that the book gives an icon, here and in the rungs below, is its own example of that lower contrast `[derived]`: on an app screen such an icon sits one grey tier lighter than its label (CRAFT-13), never under the floor of COLOR-6 for a mark that carries meaning.
**✗ WRONG.** A sidebar nav uses solid near-black icons next to lighter nav-label text — the heavy icons out-compete the labels they support; a card border flips between too dark (harsh) and too light (nearly invisible), neither working.
**✓ RIGHT.** Icons lightened to grey while the labels keep the dark color — the text now reads as primary; the border stays at its soft color but widens to 2px, gaining presence without harshness.
**Crop.** RU-16.
**Score — grounded ladder (0→10)**
- **0** — icons render darker/heavier than the labels they support (near-black icon beside lighter text), and/or a border sits at an unresolved extreme — harsh near-text contrast or near-invisible *(source: Refactoring UI pp.56–59, the hsl(212,20%,13%) sidebar-icon ✗)*.
- **2** — correction attempted but overshot/undershot: icon lightened too little, or a border darkened rather than widened *(source: Refactoring UI pp.57–59)*.
- **4** — mixed: some icon rows sit below their labels' contrast and/or some borders widened, but at least one icon–label pair or border remains unbalanced *(source: Refactoring UI p.57)*.
- **5 — THRESHOLD** — everywhere a label is primary, a supporting icon that carries more ink than the label has a contrast ratio against the background LOWER than the label's (an outline icon at the stroke of CRAFT-13 may share the colour of its text `[derived]`); no structural border at either extreme *(source: Refactoring UI p.57)*.
- **6** — + de-emphasis done only by lowering contrast/softening color, never by shrinking below legible/tappable size *(source: Refactoring UI p.57 "lower the contrast of the icon")*.
- **7** — + faint borders/thin strokes strengthened by WIDENING (1px→2px) at the same soft color, never by darkening more than ~10 HSL lightness points in one step *(source: Refactoring UI pp.58–59)*.
- **8–9** — + ink proportionality holds everywhere: no supporting element (meta text, divider, timestamp, badge) carries more "ink" (bolder/darker/heavier) than the primary element it accompanies *(source: Refactoring UI p.56 surface-area mechanism, the 90px² vs 50px² glyph)*.
- **10** — the ✓ standard precisely (icon hsl(212,20%,68%) vs dark label, on an app screen the grey tier that the test names `[derived]`; border 1px→2px held at its soft color) — every weight/contrast decision in the view intentional and balanced *(source: Refactoring UI pp.56–59)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** low (Refactoring UI rates it low-med: a refinement-level fix, mattering most in icon-heavy or bordered-list UIs).

### HIER-7 — Reserve distinctiveness for the one thing that matters (Von Restorff)
**Rule.** The one visually different item in a uniform set is the one noticed and remembered; spend difference on the single most important action/fact, and compensate mid-list burial with distinctiveness.
**Grounding.**
- Laws of UX, p.93, from von Restorff's 1933 isolation-paradigm study. Its confirm-modal case: emphasising the destructive action guides users who mean to delete and protects those who do not reinforced "for extra safety" by a warning icon in the modal's header (p.97).
- Universal Principles, p.254. Serial-position twin, p.220, p.221; a critical mid-list item therefore needs isolation-effect compensation.

Mechanism: distinctiveness both attracts intenders to the right target and protects everyone else from mis-selection — one lever, two safety effects.
**Objective test.** (a) Confirm dialogs: destructive vs safe buttons must differ on ≥1 visual channel (color saturation, fill vs outline, icon presence); script check — identical computed `background-color` AND `font-weight` on both action buttons = fail. (b) Lists/menus of ≥7 items: the single most consequential item sits at position 1 or last, not positions 3 through (n−2); if it must sit mid-list, a von Restorff–style distinct treatment (danger block, distinct color) must compensate.
**✗ WRONG.** A "Delete Account?" modal renders "Cancel" and "Delete" as twin grey outline buttons, same size, same color; a 12-item settings menu buries "Permanently delete all data" at position 7, styled identically to the 11 routine options around it.
**✓ RIGHT.** Neutral outlined Cancel beside a solid-red Delete with a warning-triangle icon in the modal header; the destructive setting moves to the end of the list or stays mid-list inside a visually distinct danger-red block.
**Crop.** LU-08, UP-06.
**Score — grounded ladder (0→10)**
- **0** — a destructive-confirm dialog renders both actions visually identical (same computed `background-color` AND `font-weight`), and/or the single most consequential item of a ≥7-item list sits dead-mid-list styled identically to its neighbors *(source: Laws of UX p.93/97, the twin-grey "Delete Account?" ✗; Universal Principles p.220 serial position)*.
- **1** — one visual channel differs but is not clearly perceptible at a glance (barely different shade) *(source: Laws of UX p.93)*.
- **3–4** — the action buttons differ clearly on exactly 1 channel (script check on computed styles passes), but a consequential mid-list item still lacks end-position or compensating treatment *(source: Laws of UX p.97; Universal Principles pp.220–221)*.
- **5 — THRESHOLD** — every confirm dialog's opposing actions differ on ≥1 clearly perceptible channel (color saturation, fill vs outline, icon) AND every most-consequential item in a ≥7-item list sits at position 1/last or carries a von Restorff–style compensating treatment *(source: Laws of UX p.97; Universal Principles pp.220–221, the 1–4% ballot effect)*.
- **6** — + at most ONE item per uniform set carries the isolation treatment — distinctiveness not duplicated within a set *(source: Universal Principles p.254 "difference in context"; Laws of UX p.93)*.
- **7** — + the differentiation signals risk semantics — the recognizable danger convention (red/warning), not an arbitrary color difference *(source: Laws of UX p.97)*.
- **8** — + placement matches convention for the item's semantics (danger options at the end, primary defaults first) *(source: Universal Principles p.220–221)*.
- **9** — + the isolated element is verified to be the screen's genuinely most consequential action/fact — distinctiveness never spent on a routine element while a consequential one stays uniform *(source: Universal Principles p.254; Laws of UX p.97 two-safety-effects mechanism)*.
- **10** — the ✓ standard across the product: neutral outlined Cancel vs solid-red Delete with warning icon in the header, applied consistently to EVERY destructive dialog; position AND isolation both correct everywhere *(source: Laws of UX p.97 Fig 8-1; Universal Principles pp.220–221, 254)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface.
**Weight.** high (Laws of UX: high — prevents a specific, high-cost error class and is script-testable; Universal Principles rates its Von Restorff/Serial Position entries med — the majority-load-bearing safety framing wins, disagreement noted).

### HIER-8 — Emphasis overuse cancels itself
**Rule.** When many elements compete via bold/color/badges, none stands out — emphasis becomes noise, and over-styled elements start reading as ads. The budget is kept by a count `[derived]`: before a screen is written, the items that may carry emphasis are listed (one leading element, which leads by size, weight and place and stays in ink, one filled action, the states that ask for an act, the current selection, the one mark of data that asks for an act); every other item is written in ink and grey (the marks of a chart take one data hue only where the design record picks the Data colour setting of DATA-11); at read-back the texts in a strong colour are counted per window against the bound of COLOR-3. One means per item `[derived]`: an item that must stand out among its peers gets ONE added means, a size, a weight, a colour, a fill, a border or a shadow: among peers of one role the means is never a size (TYPE-1), and a shadow always counts as a means (with no look named, DEPTH-3 also keeps a card at rest free of a shadow); a large figure is in ink; a text in colour is not also heavy and on a fill. Not counted: the look that a control has by its kind (the fill of the one primary button, the border of an input), the edge that the picked look gives every card, the size and weight that a text has by its role (TYPE-1), the second channel that a state colour owes (its icon or its word: COLOR-7), and the state of the selected item, which is a state and not an emphasis (NAV-5, TABLE-7). Counted once `[derived]`: the soft label of a state (COLOR-6), whose pale tint and text of the same hue are one means, not a colour and a fill.
**Grounding.**
- Universal Principles: "If everything is highlighted, then nothing is highlighted." (p.254)
- Laws of UX, p.104 It connects this to banner blindness (p.96) — warning that emphasised content may be mistaken for an ad if it sits in a bright box in ad-like corner placement (p.96).
- Don't Make Me Think, p.62

Mechanism: emphasis works only as a difference against a quiet baseline; each additional emphasized element consumes the baseline everyone else depends on — and past the ad-convention threshold, users reflexively filter the emphasized element out entirely.
**Objective test.** (a) More than ~2 unrelated elements at the SAME top emphasis level (same saturation/size treatment) on one screen = diluted. (b) Compute emphasized-element-count / total-visible-element-count; a ratio above ~15–20% is self-canceling (UP's threshold); Krug's coarser bound — more than ~30% of visible elements carrying any emphasis treatment — signals over-formatting. (c) Any important element isolated in a bordered box with a bright color block in ad-like corner placement = false-banner risk regardless of count. (d) `[derived]` At most one lit or featured object per view (a highlighted card, a "recommended" tile), and its badge stays in quiet ink, never a second saturated colour. (e) `[derived]` Count the texts in a strong colour in one window: the bound of COLOR-3 holds, and each such text is the one filled action, the current selection, a state that asks for an act or the one mark of data that asks for an act, the places that rule names; the leading element leads by size, weight and place, and its colour is ink. (f) `[derived]` An item that stacks two added means of emphasis (a text in colour that is also heavy and on a fill; a large figure that is also coloured; a chip in colour that also casts a shadow) = fail; the look of a control by its kind, the edge that the picked look gives every card, the size and weight of a text's role, the second channel of a state colour and the state of the selected item are not counted, and the soft label of a state (COLOR-6) counts as one means, not as a colour and a fill.
**✗ WRONG.** Six saturated-orange badges ("New!", "Beta", "Hot", "Updated", "Limited", "Popular") scattered across unrelated cards; a dashboard where 9 of 12 stat tiles are bolded red because each owner independently decided their metric was "important" — nothing stands out anymore.
**✓ RIGHT.** One genuine callout keeps emphasis — the single tile representing an active incident renders in red (on an app screen its mark, the word of the state in the state colour with its icon in the colour of that word: the figure stays in ink and the tile takes no tint `[derived]`) — while the other tiles and cards return to the uniform neutral style, restoring the "different from the rest" contrast the effect depends on.
**Crop.** LU-18.
**Score — grounded ladder (0→10)**
- **0** — >4 unrelated elements share the same top emphasis level, or effectively every element carries an emphasis treatment — nothing stands out (the 6-orange-badges / 9-of-12-red-tiles state) *(source: Laws of UX p.104; Universal Principles p.254 "if everything is highlighted…"; Don't Make Me Think p.62)*.
- **2** — 3–4 competing top-emphasis elements, or ~50–70% of visible elements emphasized — the focal point diluted but not eliminated *(source: Laws of UX p.104; Don't Make Me Think p.62)*.
- **4** — emphasis ratio down to ~30–40% of visible elements — inside Krug's coarser over-formatting bound, borderline *(source: Don't Make Me Think p.62)*.
- **5 — THRESHOLD** — ≤2 unrelated elements at the same top emphasis level AND emphasized/total ratio ≤~20% AND no important element isolated in a bright bordered box at ad-like corner placement *(source: Universal Principles p.254 dilution threshold; Laws of UX pp.96, 104 banner-blindness)*.
- **6** — emphasis ratio ≤~15% — the strict edge of the book's own dilution band *(source: Universal Principles p.254)*.
- **7** — + the emphasized element(s) verified to be the genuinely most user/business-relevant items on the screen — emphasis purposeful, not incidental *(source: Laws of UX p.104; Universal Principles p.254)*.
- **8** — + a quiet uniform neutral baseline exists: no two saturated treatments without a semantic difference between them *(source: Don't Make Me Think p.62 "tough decisions"; Laws of UX p.104)*.
- **9** — at most ONE element on screen carries a saturated/alarm-class treatment, everything else neutral *(source: Laws of UX p.104 ✓ dashboard)*.
- **10** — that single isolated element marks a genuine anomaly/incident — the book's own single-red-tile standard, restoring true "differs from the rest" contrast *(source: Universal Principles p.254; Laws of UX p.104)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (Laws of UX med, Universal Principles med, Krug med — unanimous; complements HIER-7's quality discipline as the count discipline).

### HIER-9 — Weight choices to guide decisions
**Rule.** When many peer options must coexist, add explicit relative-importance signals (recommended/default/popular), never a flat unweighted list.
**Grounding.**
- Laws of UX: Netflix found its customers needed an average of 18 minutes to find something to watch due to option overload, and introduced "Trending Now" and "Popular on Netflix" as ways to give weight to some options through the social proof that others enjoyed them (p.45).
- Universal Principles (Nudge), p.170 The default must be the option that "does the most good and least harm" for the majority (p.170) — the pension-enrollment case shows a default flip alone changing savings rates "dramatically" while employees stay free to join, change plans or not join.

Mechanism: weighting converts an O(n) evaluation of peers into a short ranked shortlist; the default/recommendation carries the majority down the least-resistance path without restricting anyone's options.
**Objective test.** A set of ≥10 peer options must carry ≥1 visually distinct priority marker (a "recommended"/"popular"/"trending" badge, ranking-by-popularity order, or a highlighted default) distinguishable from all siblings. Companion default-check: any pre-selected option must be the one doing the most good and least harm for the majority of users — not the one cheapest for the business.
**✗ WRONG.** 20 identically-styled options in arbitrary (release-date) order, zero weighting or recommendation signal anywhere; a settings screen whose every data-sharing toggle defaults ON for the business's benefit.
**✓ RIGHT.** A ranked "Popular" row plus a badge on the recommended pick, siblings staying quiet; defaults set to the user-favorable option with opt-in left fully open.
**Crop.** LU-09.
**Score — grounded ladder (0→10)**
- **0** — a set of ≥10 peer options carries zero weighting signal anywhere (arbitrary order, identical styling) and/or pre-selected defaults are set for business benefit (e.g. all data-sharing toggles ON) *(source: Laws of UX p.45, the 20-titles-release-order ✗; Universal Principles p.170 Nudge)*.
- **2** — a signal exists but is buried, inconsistent, or covers a tiny fraction of a much larger set (one small badge on a 50-item list); defaults mixed user/business with no policy *(source: Laws of UX p.45; Universal Principles p.170)*.
- **4** — one clearly visible weighting signal present, but pre-selected defaults not verifiably user-favorable *(source: Laws of UX p.45)*.
- **5 — THRESHOLD** — ≥1 clearly visible priority marker (recommended/popular badge, popularity-rank order, or highlighted default) distinguishable from all siblings AND every pre-selected default is the option doing the most good/least harm for the majority *(source: Laws of UX p.45; Universal Principles p.170)*.
- **6** — + the marker applied to ≤~20% of the options so it still ranks — priority styling not repeated into meaninglessness `[derived: Laws of UX p.45 curation mechanism]`.
- **7** — + changing or opting out of the default/recommendation is one visible step from the option itself — "free to join, change plans, or not join" *(source: Universal Principles p.170)*.
- **8–9** — multiple complementary weighting signals (e.g. a ranked row AND a badge on top items) consistently applied across the option set *(source: Laws of UX p.45)*.
- **10** — the ✓ Netflix + pension-default standard: mutually-reinforcing curation signals converting the flat list into a ranked shortlist, with defaults measurably improving user outcomes while leaving full freedom intact *(source: Laws of UX p.45; Universal Principles p.170)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface (small option sets with no defaults).
**Weight.** med (Laws of UX: med — load-bearing only for large-catalog contexts; Universal Principles rates Nudge high for the defaults-ethics half — the catalog-weighting core is the majority framing, disagreement noted).

### HIER-10 — Attention devices match the product's tone
**Rule.** Draw attention via contrast proportionally to the app's declared personality; a calm tool must not use jarring devices, and a critical alert must not whisper.
**Grounding.**
- About Face, Ch17, p.422 a loud attention-grabber in a serene app breaks the promise the app made (p.423)
- Don't Make Me Think supplies the inverse calibration, p.109

Mechanism: attention devices spend the product's tonal credibility — disproportion in either direction (jarring device in a calm product, whispered critical alert) breaks the experience promise or under-communicates real severity; and designers systematically over-estimate how loud their own cues read.
**Objective test.** Inventory every attention-drawing device (badge, animation, color flash, sound) and cross-check its intensity (motion amplitude, saturation, sound level) against the product's documented tone/brand keywords ("calm," "professional," "playful"); flag disproportion in EITHER direction — too jarring for the declared tone, or too subtle for a genuine safety/critical alert. Severity mapping check: a routine state and a critical state sharing the same device intensity = fail.
**✗ WRONG.** A meditation app branded "calm, serene" uses a bright red rapidly-blinking badge and a harsh alarm for a routine "time for your session" reminder; the same product renders a genuinely critical alert in quiet grey.
**✓ RIGHT.** Routine states stay quiet (a soft single-pulse and gentle chime at most); the one critical state gets a single strong multi-channel cue — proportional to real severity, and consistent with the product's stated tone everywhere else.
**Crop.** none (checklist principle).
**Score — grounded ladder (0→10)**
- **0** — a maximally jarring device (blink/klaxon-class: rapid blink, looping alarm, saturated flashing) fires for a routine state in a declared-calm product, and/or a genuine critical alert renders at quiet/routine intensity (grey whisper) *(source: About Face Ch17 pp.422–423, the blink tag and the klaxon-in-a-serene-app case)*.
- **2** — a device somewhat mismatched to the declared tone (slightly too energetic for a calm brand) but not maximally jarring *(source: About Face p.423)*.
- **4** — exactly one mismatched device remains; all others proportional to the documented tone keywords `[derived: About Face p.423]`.
- **5 — THRESHOLD** — every attention device's intensity (motion amplitude, saturation, sound level) matches the product's documented tone keywords — zero mismatches in either direction *(source: About Face pp.422–423)*.
- **6** — + routine and critical states use device intensities that differ on ≥1 channel — severity begins to map onto intensity *(source: About Face p.423)*.
- **7** — routine and critical differ on ≥2 channels (motion, color, sound), and no routine/frequent state uses any blink/alarm/flash-class device *(source: About Face pp.422–423)*.
- **8–9** — + every genuine safety/critical alert uses a strong multi-channel cue — never whispered; cue strength set knowing designers under-estimate needed prominence ("make it twice as prominent") *(source: About Face p.423; Don't Make Me Think p.109)*.
- **10** — attention precisely calibrated to tone AND importance everywhere: routine = soft single-pulse/gentle chime at most, the one critical state = a single strong multi-channel cue, distinguishable without breaking the brand promise *(source: About Face pp.422–423 ✓ calibration)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no attention-drawing devices on the surface, or no documented tone to check against.
**Weight.** low (About Face rates it low-med: tone-dependent and only assessable when tone keywords are documented; rounded low).

### HIER-11 — Focal order and visual flow
**Rule.** Set up few strong focal points and implied lines so the eye reads the screen in the intended 1-2-3 order; the CTA sits at the end of the reading path, never before the content that motivates it.
**Grounding.**
- Designing Interfaces, p.221, p.222. Alignment builds the path, p.220; the older Uber home page's hero (p.221).
- Don't Make Me Think: without hierarchy users fall back on slowly scanning the page for telling words (p.58) — the flow either preprocesses the page or the user word-scans.

Mechanism: the eye moves focal-point-to-focal-point from strongest to weakest along implied lines; the designer either scripts that sequence so it ends at the intended action, or competing focal points fragment it and the narrative never completes.
**Objective test.** (a) Count distinct high-contrast/high-saturation focal points outside the intended reading path: >3 = flow defect. (b) Trace the implied line formed by aligned edges (and any photo subject's gaze direction) from the entry point: it must terminate at the intended next action, not run off-page or dead-end at a decorative element. (c) The CTA sits after the content that motivates it, at the natural reading-order endpoint — a CTA placed before or beside unread content is a flow failure. (d) One honest squint yields a stable 1-2-3 focal order; no discernible order = failed hierarchy.
**✗ WRONG.** A landing page has a saturated-red "Sale" badge, a bright yellow trust-seal, and an orange CTA all fighting simultaneously; the CTA sits above the value-proposition copy it depends on; the hero photo's subject gazes off-frame away from the headline, pulling the eye off the conversion path.
**✓ RIGHT.** One dominant accent is reserved for the CTA, placed immediately after the copy that motivates it; aligned edges and the hero subject's gaze form implied lines leading INTO the reading path, which terminates on the CTA.
**Crop.** DI-07, DI-08, DI-02.
**Score — grounded ladder (0→10)**
- **0** — >3 competing high-saturation focal points outside the intended path and/or the CTA placed before the copy that motivates it; the implied line runs off-page or dead-ends at a decorative element; no discernible squint order — the user is reduced to word-scanning *(source: Designing Interfaces pp.221–222, the multi-badge landing ✗; Don't Make Me Think p.58)*.
- **2** — focal-point count controlled (≤3) but reading order violated on one axis — the CTA still precedes or sits beside its motivating copy *(source: Designing Interfaces p.222)*.
- **3** — an implied line exists but terminates at a neutral/empty area — it doesn't mislead, but doesn't route either *(source: Designing Interfaces p.220)*.
- **5 — THRESHOLD** — ≤3 strong focal points outside the intended reading path AND the primary CTA sits after the content that motivates it, at the natural reading-order endpoint *(source: Designing Interfaces pp.221–222)*.
- **6** — + the implied line formed by aligned edges (and any photo subject's gaze) traces from the entry point to the intended next action *(source: Designing Interfaces pp.220–221)*.
- **7** — + the single dominant accent color is reserved for the primary CTA — zero accent on decoration; on an app screen the accent stands on the places that COLOR-3 names, and on no other `[derived]` *(source: Designing Interfaces p.221 "only a few" focal points)*.
- **8** — ≤1 focal point outside the path AND one honest squint yields the same stable first–second–third order on repeat *(source: Designing Interfaces p.221; Don't Make Me Think p.58)*.
- **9** — multiple aligned elements (headline, subhead, CTA) reinforce ONE continuous uninterrupted line; closure/whitespace shapes used deliberately *(source: Designing Interfaces pp.220–222 "arrange the critical pieces… along a continuous line")*.
- **10** — the full subconscious-guidance chain of the book's Uber hero (Fig 4-16/4-18): gaze + alignment + whitespace cooperate to route the eye through every important element in order, terminating exactly on the CTA, with zero competing distractions *(source: Designing Interfaces pp.221–222)*.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface.
**Weight.** high (Designing Interfaces: high — the payoff principle for the whole visual-hierarchy cluster; Krug's flow framing concurs).

### HIER-12 — A heading stands alone: no small label above it [derived]
**Rule.** No small label (a kicker) is set above a heading by habit; a line above a heading stays only when it carries a fact the heading does not.
**Grounding.** Derived — no book states it; feedback from the person who picked the look named it, and two quotes of this file entail it:
- Refactoring UI, quoted under HIER-5, p.55 Mechanism: the title already is the label of its section; a second label above it labels the label, and the content waits behind two lines of chrome.
- Universal Principles, quoted under HIER-8: "If everything is highlighted, then nothing is highlighted." (p.254) Mechanism: a small tracked line above every heading is an emphasis device spent on each section alike; repeated, it marks nothing.
- Convergence: a kicker over every heading is one of the marks of generated design; it adds a line and no fact.
**Objective test.** Count the headings that carry a smaller line of text directly above them. Each such line must hold a fact the heading lacks (a date, a count, a state, the parent it belongs to). A category word above a heading that already names the section (e.g. "OVERVIEW" over "Stock") = fail. Three or more headings on one screen each with a kicker = the habit, fail.
**✗ WRONG.** "OVERVIEW" in tracked capitals above "Stock"; "ACTIVITY" above "Recent changes"; every card on the screen opens with the same two-line head.
**✓ RIGHT.** The heading alone: "Stock". Where a line above is kept, it carries a fact: "Updated 14:02" above a report title.
**Crop.** none.
**Score — grounded ladder (0→10)**
- **0** — three or more headings on one screen each carry a kicker that repeats or generalises the heading `[derived]`.
- **2** — one or two such kickers remain `[derived]`.
- **4** — no kicker repeats its heading, but a line above a heading still carries no fact the heading lacks `[derived]`.
- **5 — THRESHOLD** — zero kickers by habit: every line set above a heading carries a fact the heading lacks *(source: Refactoring UI p.55 titles as supportive content)* `[derived]`.
- **6** — + such a line is quieter than its heading (smaller, lighter), never in capitals as an emphasis cue *(source: Universal Principles p.254)* `[derived]`.
- **7** — + at most one heading per view carries a line above it `[derived]`.
- **8–9** — + headings are short names of their sections, with no number set before them unless the order carries information (COPY-6) `[derived]`.
- **10** — every heading on the surface stands alone or under one fact-carrying line; nothing above a heading is decoration `[derived]`.

Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface.
**Weight.** med (derived principle with no direct expert weight line; seeded by HIER-8, med: one more emphasis device spent on nothing).

### HIER-13 — A block title carries its scope beside it [derived]
**Rule.** The title of a block is followed, on the same line, by its scope in paler and lighter text: the period, the place, the part or the unit. The title names the thing, the scope says which part of it is shown.
**Grounding.** No book states it; a count and its mechanism:
- Counted blind `[derived]`: 4 of 5 dashboards picked by one demanding person, against 1 of 40 others.
- Mechanism: a figure means nothing without its range. A range that stands only in a filter at the top of the page is missed, and a second line under the title costs height in every block.
**Objective test.** Cover the filters. From the title line alone, say for each block with figures, a chart or a list which period, place or part it shows. A block whose scope cannot be told = fail. The scope stands beside the heading and never inside it, in the second text grey, at the size of the body text or one step under. A block that shows all there is needs none. It is no small label above the heading (HIER-12).
**✗ WRONG.** "Revenue" over a chart, with its period in a filter at the other end of the page.
**✓ RIGHT.** "Revenue" in strong ink, then "last twelve weeks, all shops" in grey on the same line.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** a figure or a chart whose period or part cannot be told `[derived]`.
- **5 — THRESHOLD:** every block tells its scope on its title line, or shows all there is `[derived]`.
- **10 — ✓** the scope follows the filter at once, and the same words stand in the export and in the note at the pointer `[derived]`.
Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2): on every overview and analysis.
