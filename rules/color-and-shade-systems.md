# Color & Shade Systems

Pillars: 1, 4.

---

### COLOR-1 — Reason in HSL or OKLCH, not hex
**Rule.** Express related colors in HSL or OKLCH (the design record names which), so hue family and saturation/lightness progression are legible in the values themselves; unrelated hex codes are the tell of an ad-hoc palette.
**Grounding.**
- Refactoring UI, p.138 — the mechanism: HSL exposes the *generative relationship* between shades (shared H, tuned S/L), so a palette can be reasoned about and extended rather than eyeballed.
- Refactoring UI defines the axes, pp.138–139, p.139, p.140.
- Caveat, same source, pp.140–141 — HSB values pasted from a design tool silently mean something else.
**Objective test.** For any set of ≥3 related palette colors: can a reviewer identify the shared hue family from the code alone? Hex triplets with no visible generative relationship (e.g. `#03369E / #507DD7 / #9FB9ED`) = the diagnostic failure HSL fixes; converted, the values must show one shared H and a monotonic S/L progression, such that a reviewer can derive a fourth consistent shade by inspection. The design record names the colour space once, HSL or OKLCH `[derived]`. The values are then read in that space: in OKLCH one shared H, a monotonic L, and chroma in place of S.
**✗ WRONG.** A donut chart's three blue segments defined as `#03369E`, `#507DD7`, `#9FB9ED` — three codes with no visible mathematical or perceptual relationship to anyone reading the CSS, despite all being "blue." Hex values with no visible relation, in a look whose record names no colour space.
**✓ RIGHT.** The same segments as `hsl(220,95%,34%) / hsl(220,65%,61%) / hsl(220,69%,80%)` — shared hue 220 explicit, darkest→lightest progression legible directly in the values, a fourth consistent shade derivable by eye. Or an OKLCH ramp at one hue, chroma falling at both ends, with OKLCH named in the design record.
**Crop.** RU-06.
**Score — grounded ladder (0→10).**
- **0 — ✗** Related color sets (≥3 colors sharing a visual family) defined in hex/RGB with no perceptible mathematical relationship legible in the values (the `#03369E/#507DD7/#9FB9ED` case) *(source: Refactoring UI p.138)*.
- **3** — Mixed tokens: some families in HSL, most still raw hex/RGB, no clear system *(source: Refactoring UI pp.138–141)*.
- **5 — THRESHOLD:** Every related family is defined in the tokens/CSS in HSL, or in OKLCH where the record names it; hue, saturation or chroma, and lightness are legible per value `[derived: the OKLCH clause]` *(source: Refactoring UI p.138)*.
- **6** — + Within each family the H value is identical (±2°) across all shades, or a deviation is an explained deliberate rotation *(source: Refactoring UI pp.138–139)*.
- **7** — + L progresses monotonically reading each family's values top-to-bottom *(source: Refactoring UI p.140)*.
- **8** — + S varies as a recognizable curve rather than scattered values `[derived: Refactoring UI pp.139, 152]`.
- **9** — + No HSB-pasted values: in an HSL look every token verified as web HSL (an HSB triplet silently means something else) *(source: Refactoring UI pp.140–141)*.
- **10 — ✓** A fourth consistent shade is derivable by inspection alone — steps regular enough to interpolate, matching the `hsl(220,…)` exemplar *(source: Refactoring UI pp.138–141)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** low (1) — per Refactoring UI's own weighting: an authoring/tooling practice that doesn't change the rendered pixel but predicts COLOR-2/4/5 quality.

### COLOR-2 — A full color system, not 5 brand swatches
**Rule.** A real UI needs 8–10 greys, 5–10 shades of 1–2 primaries, and 5–10 shades per semantic family (success/warning/danger + accents), defined up front — preventing the near-identical-ad-hoc-shades drift.
**Grounding.**
- Refactoring UI, p.143 — the five-swatch generator palette applied to a real chat product is the book's own garish failure case (p.142): every panel, alert, and hover state forced onto one of five flat values.
- On greys, p.144
- On overall scope, p.147 — pre-defining the scale up front is what prevents scattered `lighten()/darken()` calls producing 35 near-identical blues.
**Objective test.** Token-file audit: distinct grey shades 8–10; shades per primary 5–10; semantic families (success/warning/danger at minimum) present with 5–10 shades each. A flat 5-hex palette with zero tonal variants fails outright; `lighten()/darken()` calls scattered in component code instead of predefined steps = drift flag. On ONE screen the neutrals in use stay few (about four: the ground, a second layer for side bars, tool bars and panels that sits slightly cooler or warmer than the content surface, the line, the ink), all of them steps of the one grey family, tinted toward the brand hue unless the record picks neutral greys (COLOR-5) `[derived]`. Each ramp step and each palette slot serves a named role (ground, hover wash, divider, filled button, running text); a step that no role consumes is not generated, and a scale numbered by role survives a theme change better than one numbered by lightness. The palette is complete only when each role owns a token: surfaces (page, card, raised layer, sunken layer, scrim), text, edges, accent, status, chart colours (5) and sidebar surfaces; a separator and a border stay two roles. A semantic colour comes as a set: ink for icon or text, a tint, an edge, and the ink used on its solid fill.
**✗ WRONG.** A team-chat app's entire visual system built from exactly five color-generator hex codes with zero tonal variants — a yellow sidebar beside a red error banner, because those were the only yellow and red available.
**✓ RIGHT.** The same app on a defined system: grey scale for text/panels/borders, a blue primary scale for nav/active states, dedicated red/yellow/green scales reserved for destructive, warning, and positive states — every UI need (hover, border, tint, alert) draws an appropriately-toned predefined step.
**Crop.** RU-22.
**Score — grounded ladder (0→10).**
- **0 — ✗** A flat ≤5-hex palette with zero tonal variants carries the whole UI ("you can't build anything with five hex codes") *(source: Refactoring UI pp.142–143)*.
- **3** — A few extra shades exist but only as scattered ad-hoc `lighten()`/`darken()` calls; no defined scale (the 35-near-identical-blues drift) *(source: Refactoring UI p.147)*.
- **5 — THRESHOLD:** A defined token scale exists: ≥5 distinct grey shades plus a defined shade scale for at least one primary *(source: Refactoring UI pp.143–144)*.
- **6** — + Grey scale reaches 8–10 distinct shades *(source: Refactoring UI p.144)*.
- **7** — + Each primary (1–2 hues) has a defined 5–10-step scale *(source: Refactoring UI p.147)*.
- **8** — + Success, warning, AND danger each present with their own 5–10-step scales (no flat single-value semantic colors) *(source: Refactoring UI p.147)*.
- **9** — + Zero one-off computed shades in component code: every rendered color resolves to a predefined step *(source: Refactoring UI p.147)*. no step or slot lacks a named role, no step lacks a consumer, and the list of roles is complete *(source: jakubkrehel/skills, referodesign/refero_skill, shadcn-ui/ui)*.
- **10 — ✓** Every UI need (text, panel, border, hover, tint, badge, alert) draws an appropriately-toned predefined step; nothing forced onto a mismatched flat value *(source: Refactoring UI pp.142–147)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** high (3) — foundational system governing every colored surface (Refactoring UI weight line).

### COLOR-3 — Restrained palette; accents earn attention
**Rule.** Near-neutral base plus a few high-contrast accents reserved for what matters; broad loud palettes fragment attention. On an app screen the colour strategy is chosen before any colour (restrained is the floor): the accent is spent on the primary action, the current selection, the one mark of data that asks for an act (DATA-11) and the focus ring (FEED-7), a state colour on state marks only (COLOR-7 keeps the two apart), and the brand colour may own ONE region of the shell (a rail or a header) as its one job `[derived]`. A state colour marks the exception `[derived]`: the state that asks for an act takes the colour, the normal state of a line stays ink and grey, a state that most lines share is said once above the list, and each item carries one coloured mark at most. One accent hue; a second hue only when two things must be told apart at a glance `[derived]`. Three style settings of the design record touch this rule: the colour strategy, the accent hues and the colour field. Their defaults are the counts of the test `[derived]`.
**Grounding.**
- About Face, Ch17, p.423 — the mechanism: visual efficiency means the eye finds what matters fast; broad palettes fragment attention across low-value elements. Too many colors is one of the book's named noise forms (p.423).
- Counted blind `[derived]`: 4 of 5 dashboards picked by one demanding person, against 5 of 40 others. Their content uses exactly one colour family beside the greys and the two state colours.
- Universal Principles: color similarity gives the strongest grouping effect when colours are few (p.226) — every added accent dilutes the grouping/emphasis power of all the others.
**Objective test.** Count distinct saturated accent colors doing emphasis work on one screen: a small fixed set (≤~3), each with a stable meaning, reserved for genuinely important information; any accent applied to a decorative element = fail. App screens `[derived]`: the accent sits on the primary action, the current selection, the one mark of data that asks for an act and the focus ring (FEED-7) only, and a state colour on state marks only: an accent on every action, chip, date or keyword = fail; a state mark in colour on every line of a list, or on a line whose state asks for no act = fail; a heavy or fully saturated colour on an inactive item = fail (a selected item may carry the accent on its icon and its label); a second accent hue where no two things must be told apart at a glance = fail, and a third accent hue = fail; the interface stays 70 to 95 percent neutral by area; in one window the texts in the accent or a state colour stay under about 5 percent of its texts, and the accent and the state colours together under 10 percent of its area, counted outside the one shell region in the brand colour; a logo, a photograph and a photo avatar are content, not counted and never recoloured to fit the count (CRAFT-9); a shell region in the brand colour counts as ONE accent role, named in the look; a surface that one colour carries beyond these bounds exists only where the design lock names it for that screen `[derived]`; no more than two colours inside one component. A screen that is grey with one accent and nothing else chosen has met this count and is still judged for plainness under CRAFT-7. On an app screen the counts of accent colors in this test and in the rungs below are counts of accent hues (one, or two where two things must be told apart at a glance; a third accent hue fails, so a bound of three in a rung reads as two at most), the state colours apart (COLOR-7), and the rungs read "one meaning" of the accent as the uses of the brand's own colour that this test names (the primary action, the current selection, the one mark of data that asks for an act, the focus ring, the one shell region) `[derived]`. Style settings of the design record `[derived]`: each default is the count above, and a picked value changes only the count it names. A value the record does not pick keeps the count above; a setting is never an allowance on its own. Colour strategy: restrained is the default. Committed lets one saturated colour carry 30 to 60 percent of the area and fill the one card that holds the figure of the screen. Full palette names 3 or 4 colour roles. Drenched sets a showcase surface in one colour. The lock line above that lets one colour carry a surface is this setting, made visible. The share of the dominant colour is measured against the band of the picked value; the accent and state uses above still hold inside it. Accent hues: one is the default. Entities gives each named entity (people, money) a second hue, the same on every screen, 2 at most. Categories gives up to 4 named categories one saturated hue each, on that category's icon ground and meter only. A hue on anything else, or a category hue that changes between screens, = fail. Colour field: none, a flat ground, is the default. Field lays 2 or 3 blurred blobs of brand hues in the top 40 to 60 percent of the screen, fading to the ground. Each blob has a blur of 30px or more. Text and controls over the field hold their contrast at the brightest point behind them (COLOR-6). Data colour `[derived]`: the marks of data stay ink and grey by default. Where the record picks the Data colour setting of DATA-11, they take its one data hue, which counts as no second accent hue. The hue count `[derived]`: list the chromatic hues of the screen across fills, text and marks of data. Greys and near-greys are not counted, and one hue at other lightness counts once; two colours within 20° are one hue. Restrained allows 4 hues: the accent and the state hues. A picked setting raises the bound only by the hues it names: a second accent for entities, the category hues, or the roles of a full palette. A disc of initials on a tinted ground is a chosen colour and counts: initials discs in several hues across a list = fail.
**✗ WRONG.** Five saturated KPI-card accents with no shared meaning; the same accent color reused decoratively on dividers and illustrations. Blue links, green chips, orange tiles and violet badges on one screen with no brand behind them; the accent on every chip, date and keyword. A list in which every line carries a green state mark. A finance dashboard whose avatars, tags, bars and states each bring their own hue: seven hues, and the eye finds no job for any.
**✓ RIGHT.** Neutral grey/white base; exactly one accent (e.g., red) meaning exactly "needs attention" (over budget, error), used nowhere else. On a branded app screen: one brand, each colour with one job: the brand colour on the rail and on the one filled button, red only for a fault. A list whose healthy lines stay in ink and grey: the colour stands on the few lines that are late, and one sentence above the list says that the rest are on time. With the committed strategy picked: one saturated colour fills the card of the main figure, and the rest of the screen stays neutral. The same dashboard with ink and grey marks, one accent on the main action, and red only on the late figure.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗** ≥6 distinct saturated accent colors doing emphasis work, no shared/traceable meaning *(source: Universal Principles p.226; About Face Ch17 p.423)*.
- **3** — 4–5 accent colors, meanings inconsistent or mixed across appearances *(source: Universal Principles p.226)*.
- **5 — THRESHOLD:** ≤3 accent colors, each with a traceable meaning; a near-neutral base is present *(source: About Face Ch17 p.423)*.
- **6** — + every accent maps to exactly one consistent meaning wherever it appears on the screen *(source: About Face Ch17 p.423)*.
- **7** — + zero saturated accents applied to decorative elements (dividers, illustrations, inert icons), and none spread over every action, chip, date or keyword *(source: About Face Ch17 p.423)* `[derived: the spread clause]`.
- **8** — + page base (backgrounds, panels, body text) is fully neutral/near-neutral; no large saturated field carries no meaning (a shell region in the brand colour carries the brand: it is one accent role, counted in the rungs above) *(source: About Face Ch17 p.423)*.
- **9** — + accent count is down to 1–2, maximizing the grouping/emphasis effect *(source: Universal Principles p.226)*.
- **10 — ✓** Exactly one accent with exactly one meaning, used nowhere else; base pure neutral *(source: About Face Ch17 p.423; Universal Principles p.226)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`. Under a picked colour strategy or accent-hue value, the rungs read their counts and the neutral base against the picked value `[derived]`.
**Weight.** high (3) — About Face's visual-efficiency weighting: directly gates scannability, a top-line craft signal.

### COLOR-4 — Shade math: saturation compensates lightness; hue carries brightness
**Rule.** Raise saturation as lightness departs 50% or extreme shades wash out; hues carry inherent perceived brightness, so rotate ≤20–30° toward/away from yellow/cyan/magenta to lighten/darken feel while preserving intensity. In OKLCH, where the design record names it (COLOR-1), the same correction reads as chroma that falls toward the lightest and darkest steps `[derived]`.
**Grounding.**
- Refactoring UI, p.152
- On perceived brightness, pp.153–154 — rotating hue toward a maximum lightens the *felt* brightness without draining intensity the way pure lightness adjustment does.
- On the rotation bound, p.157 The book's own failure case: its yellow scale darkened by lightness alone goes muddy olive; rotated toward orange with rising saturation it goes rich brown (p.156).
**Objective test.** Plot S vs L across a 5–9-step shade scale of one hue: flat/constant S while L sweeps ~10–90% = washed-out extremes; S must visibly rise at both ends relative to the middle step. Hue-rotation lightening/darkening: |ΔH| between base and variant ≤30° (beyond that it reads as a different hue, not a shade). In OKLCH `[derived]`: chroma falls toward the lightest and darkest steps, at one hue. An OKLCH ramp read by the HSL saturation test is a misread, not a fault.
**✗ WRONG.** A yellow→dark scale built by dropping lightness only, saturation held constant — the dark steps read as dull, muddy olive-green. An OKLCH ramp judged by the HSL saturation rule, so its correct falling chroma is marked as a fault.
**✓ RIGHT.** The same scale rotating hue toward orange as lightness decreases while saturating at the dark end — warm, rich brown/amber darks that keep their intensity.
**Crop.** RU-07.
**Score — grounded ladder (0→10).**
- **0 — ✗** S flat/constant while L sweeps across the scale; both extremes read washed out *(source: Refactoring UI p.152)*.
- **3** — S rises at only one end of the scale; the other extreme still washes out *(source: Refactoring UI p.152)*.
- **5 — THRESHOLD:** S visibly rises at BOTH extreme steps relative to the mid step; no washed-out extreme in side-by-side comparison *(source: Refactoring UI p.152)*.
- **6** — + every hue-rotation lighten/darken variant stays within |ΔH| ≤30° of base where rotation is used *(source: Refactoring UI p.157)*.
- **7** — + rotation direction is correct: toward a perceived-brightness maximum (yellow/cyan/magenta) to lighten, away to darken *(source: Refactoring UI pp.153–154, 157)*.
- **8** — + no muddy-extreme symptom anywhere — wherever lightness-only darkening risked going muddy, rotation was used instead *(source: Refactoring UI p.156)*.
- **9** — + the S-vs-L curve reads as a deliberate shape across the whole scale, not scattered ad-hoc values `[derived: Refactoring UI pp.139, 152]`.
- **10 — ✓** Matches the book's exemplar: rich, intensity-preserving darks/lights via combined S-compensation and bounded hue rotation *(source: Refactoring UI pp.152–157)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. In an OKLCH look (COLOR-1) each rung that asks S to rise reads chroma falling toward the ends instead `[derived]`.
**Weight.** med (2) — a refinement on top of COLOR-2; matters once a full scale exists (Refactoring UI weight line).

### COLOR-5 — Greys are rarely neutral
**Rule.** Tint greys slightly warm or cool for deliberate temperature; 0%-saturation grey reads lifeless, and grey scales need the same extreme-end saturation correction. The grey temperature is a style setting of the design record `[derived]`: tinted is the default, and neutral passes only when the record picks it. The faintest text tier carries meta only, and a text colour over a changing ground is solid `[derived]`.
**Grounding.**
- Refactoring UI, p.158 — temperature is a deliberate personality decision, not an accident of the token file.
- Same source, on keeping it consistent, p.160 Book worked values: cool ≈ hue 208, warm ≈ hue 40, S 12–21%.
**Objective test.** Inspect the grey token scale's HSL values: every step at S:0% on a product wanting a cool/warm feel = flag; tinted scales carry small non-zero S (book range 12–21% at hue ~208 cool or ~40 warm) with S rising — not flat — toward the lightest/darkest ends. Text `[derived]`: the ink is a near-black step of the same family, never pure `#000`; secondary text is a step of that family or of the surface hue, never a neutral grey laid on a coloured ground; text that is read never sits under 60 percent opacity. Text has three tiers at most `[derived]`: the ink and two greys; the second sits at about 70 percent of the ink and the third never under the floor above; on a ground that is not white each tier is measured (COLOR-6). The third tier carries meta and captions only `[derived]`: a paragraph of two or more sentences in it = flag. A text colour set with any transparency over a ground that changes (a photo, a gradient, a colour field) = flag. A hairline on a fixed ground follows GEST-5. Neutral greys, where the record picks them `[derived]`: on a dark ground the three channels of each grey token stay within 6 of each other. On a light ground they stay within 10. The tint checks above are then not read, and one temperature holds per product.
**✗ WRONG.** An invoicing dashboard's grey ramp built at flat 0% saturation throughout — personality-free, and the extreme shades visibly duller than the mid-tones. A help paragraph in the palest grey, set with `rgba(0,0,0,.4)` over a gradient.
**✓ RIGHT.** The same ramp rebuilt with a consistent slight blue tint (hue ~208, S 12–21%, rising at the ends) — a deliberate cool temperature, no washout at the extremes. The help paragraph in the ink; the date beside it in the third tier, as a solid hex. A quiet look whose record picks neutral greys keeps every grey within a few points between channels.
**Crop.** RU-23.
**Score — grounded ladder (0→10).**
- **0 — ✗** Every grey step at flat 0% saturation — personality-free and no temperature *(source: Refactoring UI p.158)*.
- **3** — Mixed: some steps at 0% saturation, some tinted; incoherent, no defined temperature *(source: Refactoring UI p.158)*.
- **5 — THRESHOLD:** Every grey step carries non-zero saturation, drawn from one hue family *(source: Refactoring UI p.158)*.
- **6** — + hue is consistent across the whole ramp (cool ≈208 or warm ≈40; no mixing of warm and cool steps) *(source: Refactoring UI pp.158, 160)*.
- **7** — + saturation rises at the lightest/darkest steps relative to the mid step (book band 12–21% at mid) *(source: Refactoring UI p.160)*.
- **8** — + no washout: extreme shades hold the same temperature read as mid-tones in side-by-side comparison *(source: Refactoring UI p.160)*.
- **9** — + saturation values sit within the book-verified range for the chosen temperature (≈12–21% at hue ~208 cool or ~40 warm) `[derived: Refactoring UI p.160]`.
- **10 — ✓** A deliberate, consistent temperature scale with zero washout anywhere, matching the book's exemplar *(source: Refactoring UI pp.158–160)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`. With neutral greys picked, the rungs read one consistent neutral temperature in place of a tint `[derived]`.
**Weight.** low (1) — Refactoring UI marks this low-med (polish-level, visible on close inspection); recorded low, single-expert call noted.

### COLOR-6 — Accessible contrast without ugliness
**Rule.** Meet 4.5:1 (3:1 large/bold text): flip the contrast — dark same-hue text on a light tint instead of white-on-saturated (which also sheds unearned visual weight) — or, for a colour with no fixed meaning, rotate the text hue brighter instead of washing toward white (a brand colour or a state colour keeps its hue `[derived]`). A label of state has no fill by default `[derived]`: the state is ink text with an icon or a small mark; a soft label (a pale tint with dark text of the same hue) stands only on a line whose state asks for an act (COLOR-3); never a solid saturated label. A filled action sits on the ink colour or on a deep accent; a saturated mid-tone fill holds no text `[derived]`.
**Grounding.**
- Laws of UX states the WCAG floor, p.101, citing WCAG SC 1.4.3.
- Refactoring UI, p.162 Its status-pill example: white-on-saturated measured 2.25:1 / 1.56:1 / 3.14:1 — all failing — flipped to dark-on-tint they hit 5.34–9.78:1 AND stop dominating the row (pp.163–164): the flip fixes accessibility and hierarchy in one move.
- Refactoring UI, dark panels, p.165 — its example moves `hsl(240,44%,89%)` → `hsl(188,100%,85%)`, 8.37:1 → 8.71:1, both AAA but the rotated one stays colorful.
- Universal Principles adds a reading-performance threshold, p.148, and warns that passing numbers can still fail, p.148, note 4.
**Objective test.** Compute contrast for every text/background pair against the size-appropriate floor: ≥4.5:1 normal text (<18px), ≥3:1 for ≥18pt or ≥14pt bold (AAA: 7:1 / 4.5:1); reading-heavy surfaces additionally ≥70% contrast. Any failing colored pill/badge: try dark-on-light-tint of the same hue BEFORE white/black; failing colored-on-colored text: try a ≤30° rotation toward cyan/magenta/yellow (60°/180°/300°) before lightening; a brand colour or a state colour keeps its hue, and its contrast is fixed by lightness first: the rotation is for a colour with no fixed meaning `[derived]`. Inverse body text at small sizes or on textured grounds = flag even when the ratio passes. Secondary text `[derived]`: pale grey text is the first fault to look for: text that goes when you squint is too light (grey `#6B7280` on white holds 4.83:1). The common status colours fail as TEXT on white (green `#10B981` 2.54:1, `#22C55E` 2.28:1; amber `#F59E0B` 2.15:1; red `#EF4444` 3.76:1; blue `#3B82F6` 3.68:1): use a darker step of the hue for the text, and white text only on a fill that holds 4.5:1; on an app screen a label of state as a solid saturated fill = fail, whatever its contrast `[derived]`. Marks that carry meaning without text (control outlines, icons, status marks, data marks) hold 3:1 against their ground. Every text pair is measured in every theme the record picks, light and dark (COLOR-12) `[derived]`. Placeholder and hint text hold 4.5:1 on the field fill. Text over a translucent or blurred layer is measured over the worst ground that can pass behind it. Filled actions `[derived]`: the label meets the floor against its fill, AND the fill is the ink colour or a deep accent under a light label. A saturated fill in the mid-tone band (OKLCH lightness 60 to 85%) carrying text = fail, even at a passing ratio: a cyan or bright green button with dark text reads weak. A pale tint with dark text of its own hue is a soft label, not a filled action.
**✗ WRONG.** White text on saturated green/yellow/red status pills — 2.25:1, 1.56:1, 3.14:1, all failing AA — and the saturated pills out-shout their rows, becoming the focal point. A pale placeholder at 2.8:1; glass-card text that fails where a bright blob passes behind it. A cyan primary button with dark text: the ratio passes, and the label still reads weak.
**✓ RIGHT.** Dark-green-on-pale-green, dark-amber-on-pale-amber pills — 5.34–9.78:1 (AA/AAA), and the softer pills sit correctly in the row's hierarchy. In a list the soft pill stands only on the lines that ask for an act; the other lines say their state in ink with a small mark. A placeholder at 4.6:1; glass text checked over the brightest blob, set slightly heavier to hold. The same button in the deep shade of the accent with a white label, or in the ink colour.
**Crop.** RU-24.
**Score — grounded ladder (0→10).**
- **0 — ✗** ≥2 failing text/background pairs, or any failing pair on primary content *(source: Laws of UX p.101; Refactoring UI p.162)*.
- **3** — Exactly one failing pair, confined to a non-primary surface *(source: Laws of UX p.101)*.
- **5 — THRESHOLD:** Every text/background pair meets the size-appropriate WCAG floor (≥4.5:1 normal <18px; ≥3:1 at ≥18pt or ≥14pt bold) *(source: Laws of UX p.101; Refactoring UI p.162)*.
- **6** — + wherever a fix was needed, it uses a hue-preserving technique (dark-on-same-hue-tint flip, a change of lightness for a brand colour or a state colour `[derived]`, or ≤30° rotation for a colour with no fixed meaning) rather than crude white/black *(source: Refactoring UI pp.163–165)*.
- **7** — + no saturated pill/badge/status element out-shouts its row after the fix *(source: Refactoring UI pp.163–164)*; every meaning-carrying icon, control outline, status mark and data mark holds ≥3:1 against its ground `[derived: the 3:1 clause]`.
- **8** — + reading-heavy surfaces exceed 70% contrast *(source: Universal Principles p.148)*.
- **9** — + no small-size inverse or high-contrast text visually bleeds into its background even where the ratio passes *(source: Universal Principles p.148, note 4)*.
- **10 — ✓** AAA-level contrast (≥7:1 / ≥4.5:1) achieved via hue-preserving technique everywhere, no bleed, correct row hierarchy *(source: Refactoring UI pp.162–165; Universal Principles p.148)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — unanimous: Refactoring UI, Laws of UX, and Universal Principles all mark this a hard accessibility floor with legal/inclusion stakes.

### COLOR-7 — Never encode meaning in color alone
**Rule.** Every color-carried state/severity/category gets a second channel (icon, label, shape, weight); multi-category encodings prefer lightness steps of ONE hue over many hues.
**Grounding.**
- Refactoring UI, p.168 Its chart fix, pp.167–168 — hence the donut rebuilt as a single-hue lightness progression.
- Laws of UX, p.101.
- Designing Interfaces: A fourth variable can ride on marker shape, which here repeats the colour hue and helps tell the three groups apart (Fig 9-6, p.438) — redundant shape+hue survives grayscale/print.
- Universal Principles ("Redundancy"), p.204; its Signal-to-Noise guidance says to "increase signal via redundant coding and highlighting" (p.224).
**Objective test.** Grayscale, deuteranopia, protanopia and tritanopia simulation: every state pair must remain distinguishable. Trend indicators: an icon/arrow present inside the colored element, still distinguishable under the same simulation. Charts with ≥3 categorical series: count independent channels per series — color alone = 1 = fail; ≥2 channels (hue + shape/line-style) = pass, or switch to one-hue lightness steps. If ≥2 series/segments merge under simulation, the encoding fails. A status hue stands at least 15° from the accent hue, so that a status colour is never taken for the accent; only the status colours a screen shows are defined `[derived]`. With a blue brand, "info" takes no blue of its own: it is ink with an icon, or it is left out `[derived]`. This rule judges the second channel of a colour that stands `[derived]`: whether a state, a trend or a figure takes a colour at all is decided by COLOR-3 and DATA-11.
**✗ WRONG.** Green vs red trend pills with no arrows — identical under red-green simulation; a blue/green/orange donut whose green and orange merge under blue-yellow simulation. Blue "info" and green "done" merging under tritanopia.
**✓ RIGHT.** ↑/↓ arrows inside the pills so direction survives the loss of hue; the donut as light/medium/dark of one blue — the lightness contrast stays legible. The same two states also told apart by icon.
**Crop.** RU-25.
**Score — grounded ladder (0→10).**
- **0 — ✗** ≥2 state/severity/category pairs merge under grayscale or colorblind simulation, and no second channel exists anywhere *(source: Refactoring UI pp.167–168; Laws of UX p.101)*.
- **3** — Exactly one pair merges under simulation, or some states carry a second channel while others rely on color alone *(source: Laws of UX p.101; Universal Principles p.204)*.
- **5 — THRESHOLD:** Every state/severity/category pair remains distinguishable under grayscale AND deuteranopia, protanopia and tritanopia simulation *(source: Refactoring UI pp.167–168)*.
- **6** — + every color-carried state also carries a second channel (icon/label/shape/weight) *(source: Laws of UX p.101; Universal Principles p.204)*.
- **7** — + charts with ≥3 categorical series use ≥2 independent channels per series, or single-hue lightness steps *(source: Refactoring UI pp.167–168; Designing Interfaces Fig 9-6 p.438)*.
- **8** — + the second channel is applied consistently across every series, not just some *(source: Designing Interfaces p.438)*.
- **9** — + each secondary cue is legible at its actual rendered size (distinct, high-contrast, not vestigial) *(source: Universal Principles p.224)*.
- **10 — ✓** Full redundant encoding everywhere, survives grayscale and all three colorblind simulations, legible at rendered size *(source: Refactoring UI pp.167–168; Laws of UX p.101; Designing Interfaces p.438; Universal Principles pp.204, 224)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — unanimous: Refactoring UI, Laws of UX, Designing Interfaces, and Universal Principles (Redundancy) all weight this high (accessibility floor).

### COLOR-8 — Color similarity is a grouping claim
**Rule.** Reusing one color across functionally unrelated elements asserts a relationship that doesn't exist; color is the strongest similarity signal and must be spent semantically.
**Grounding.**
- Universal Principles, p.226 Guideline, p.226 — because color grouping is involuntary, a shared color IS a claim of relatedness whether intended or not.
- Designing Interfaces, p.218 — the inverse binds too: identical treatment on non-alternatives claims a false equivalence, and different treatment on the same role implies (wrongly) different behavior.
**Objective test.** Map each accent color to its semantic role: one color → one role. A hue appearing on interactive AND decorative AND status elements = fail. >~6–7 hues encoding one categorical dimension = grouping degraded (UP's count threshold). Same-role controls across the app must share the same {color, shape, radius, size} tuple; any outlier not explained by a documented state = fail. A state colour is never used against its meaning `[derived]`: the danger colour on an action that destroys nothing = fail. On an app screen the places that COLOR-3 names for the accent count as its one role `[derived]`. A status colour stands at least 15° of hue from the accent; where the brand is red, the act that destroys takes an outline and an icon in place of the colour (jakubkrehel/skills, MIT).
**✗ WRONG.** Brand blue on links, inert icons, a status chip, and a decorative divider — four unrelated roles claiming kinship.
**✓ RIGHT.** Blue = interactive, amber = warning, grey = inert — each color one job, each job one color.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗** Some hue spans interactive AND decorative AND status roles at once — false kinship across unrelated roles *(source: Universal Principles p.226; Designing Interfaces p.218)*.
- **3** — One hue spans two roles, or >7 hues encode a single categorical dimension *(source: Universal Principles p.226)*.
- **5 — THRESHOLD:** Every accent hue maps to exactly one semantic role; ≤7 hues encode any single categorical dimension *(source: Universal Principles p.226)*.
- **6** — + same-role controls across the surface share the same {color, shape, radius, size} tuple, with at most one unexplained outlier *(source: Designing Interfaces p.218)*.
- **7** — + no identical distinctive treatment is shared by functionally non-equivalent elements *(source: Designing Interfaces p.218)*.
- **8** — + hue count per categorical dimension is down to ≤6 (fewest colors for strongest grouping) *(source: Universal Principles p.226)*.
- **9** — + zero same-role outliers anywhere across the surface *(source: Designing Interfaces p.218)*.
- **10 — ✓** One color, one role, one job everywhere; minimal hue count; no false kinship anywhere *(source: Universal Principles p.226; Designing Interfaces p.218)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — Universal Principles weights Similarity med; sole expert weight line for this principle.

### COLOR-9 — Text over imagery needs contrast normalization
**Rule.** A busy photo spans light and dark regions; no single text color survives. First move or crop the words onto a calm part of the photo or a solid box. Only when that fails, reduce the image's dynamics: overlay tint, lowered contrast + raised brightness, desaturate + multiply brand color, or a zero-offset large-blur text glow.
**Grounding.**
- Refactoring UI, pp.202–203 — fix the background's luminance range, not the text.
- Same source, the four worked techniques: semi-transparent overlay `background-color: hsla(0,0%,0%,.55)` (p.203); "Brightness: +40%, Contrast: -70%" (p.204, p.205); text-shadow-as-glow `text-shadow: 0 0 50px hsla(0,0%,0%,.4)` to preserve more of the photo's dynamics (p.206).
**Objective test.** Sample pixel luminance directly behind the headline across its full width: a span crossing both very-light and very-dark regions with no correction = fail. Post-fix, re-sample: the luminance range behind the text must be narrow enough that ONE text color holds WCAG-legible contrast (size-appropriate floor per COLOR-6) end-to-end. Order `[derived]`: when one text colour fails behind the words, first move them to a calm area or a solid box, or crop the photo. An overlay laid where a calm area was free = flag. A neutral glow behind text stays a technique of this rule; a coloured glow is a look the record picks (DEPTH-4).
**✗ WRONG.** A white hero headline over an untreated office photo — legible where it crosses a dark jacket, invisible where it crosses a bright window. A 55% black scrim over a whole photo with an empty sky beside the headline.
**✓ RIGHT.** A 55%-black overlay (`hsla(0,0%,0%,.55)`) applied over the whole photo, because no calm area could take the headline — every part of the headline sits on a uniformly darkened ground, legible along its entire length. Where an empty sky sits beside the headline, the headline moves onto the sky and no overlay is laid.
**Crop.** RU-27.
**Score — grounded ladder (0→10).**
- **0 — ✗** Text is illegible over a whole region; no correction applied where text crosses mixed light/dark regions *(source: Refactoring UI pp.202–203)*.
- **3** — A correction exists but the sampled luminance range still stays too wide for consistent legibility *(source: Refactoring UI pp.203–206)*.
- **5 — THRESHOLD:** Post-fix, the luminance range behind the text is narrow enough that ONE text color holds the size-appropriate WCAG floor (per COLOR-6) end-to-end *(source: Refactoring UI pp.202–203)*.
- **6** — + the fix moves the words to a calm area or a solid box, or it is one of the book's named techniques: overlay tint, lowered contrast + raised brightness, desaturate + multiply, or a zero-offset large-blur glow *(source: Refactoring UI pp.203–206)*.
- **7** — + the fix holds along the text's entire width, with no more than one narrow crossing that was ever even at risk *(source: Refactoring UI pp.202–203)*.
- **8** — + the technique flattens no more than needed for legibility, retaining photo detail where the aesthetic calls for it *(source: Refactoring UI p.206)*.
- **9** — + no crossing anywhere on the surface is left unaddressed where text sits over mixed light/dark image regions *(source: Refactoring UI pp.202–203)*.
- **10 — ✓** Matches the book's exemplar: uniform legibility end-to-end achieved with minimal flattening (technique choice fits the aesthetic, e.g. glow over blanket overlay) *(source: Refactoring UI pp.202–206)*.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2) — Refactoring UI: matters specifically for hero/marketing photography sections, not control-dense app UIs.

### COLOR-10 — The ground is white or a true neutral unless the look chose otherwise [derived]
**Rule.** The page ground of a working screen is white or the lightest step of the one grey family; a cream, beige, sand or warm-paper ground is never a look the designer picks: it stands only where the person's own words or their brand ask for it. A strong colour field picked in the design record is not this ground. A dark theme that the design record picks has a near-black ground of the grey family and is judged by COLOR-12 `[derived]`.
**Grounding.** Derived — no book states it; feedback from the person who picked the look named it, and two sources entail it:
- Refactoring UI, quoted under COLOR-5, p.158 Mechanism: temperature is a deliberate personality decision, not an accident of the token file; a warm ground nobody chose is that accident at the size of the whole page.
- About Face, quoted under COLOR-3: a restricted palette of mostly neutral colours with a few high-contrast accents (Ch17, p.423). Mechanism: the ground is the largest field on the screen; a tinted ground spends colour on the one element that carries no information.
- Convergence: a warm paper ground under white cards is one of the default looks of generated design; it reads as nobody's choice, and it weakens every accent set on it.
**Objective test.** Read the page ground's HSL: it equals white or the lightest step of the grey scale (COLOR-5). A ground warmer than that step (cream, beige, paper: e.g. `#FAF7F2`, hsl(38, 44%, 96%)) passes ONLY when the person's own words or their brand ask for it, quoted in the design record; it is then scored BY-DESIGN. A warm light ground that only the designer's look names = fail. White cards on a cream page = fail. A dark theme the record picks (dark, or both) is judged by COLOR-12, not by the white ground above `[derived]`.
**✗ WRONG.** A dashboard on `#FAF7F2` with white cards, because the default page tint of the generator was never questioned.
**✓ RIGHT.** A pure white ground with neutral grey panels; or a warm ground that the person asked for in their own words, quoted in the record, with every grey step tinted to match.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗** A cream, beige or warm-paper page ground that the person never asked for, with white cards set on it `[derived]`.
- **3** — The ground is neutral, but panels or cards carry a warm tint that no lock names (two temperatures on one screen) *(source: Refactoring UI pp.158, 160)* `[derived]`.
- **5 — THRESHOLD:** The page ground is white or the lightest step of the grey family, or the person's quoted words ask for its colour *(source: Refactoring UI p.158)* `[derived]`.
- **6** — + panels, cards and bars on that ground are steps of the same family (one temperature) *(source: Refactoring UI p.160)* `[derived]`.
- **7** — + no second ground tone appears on the screen without a stated job (COLOR-8) `[derived]`.
- **8** — + secondary text and lines on that ground hold their contrast floors (COLOR-6) `[derived]`.
- **9** — + the same ground on every screen of the app (XCON-1) `[derived]`.
- **10 — ✓** Ground, panels and ink read as one chosen family across all screens side by side; nothing on the page is tinted by accident `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by COLOR-3 (high) and COLOR-5 (low).

### COLOR-11 — The default hues of generated design need a reason [derived]
**Rule.** Indigo or violet as the main colour, a purple-to-blue gradient, and cyan or neon ink on near-black are the hues a generator reaches for unasked; the main colour comes from the brand or from the picked look, and a default hue stays only with that reason.
**Grounding.** Derived — no book states it; feedback from the person who picked the look named it, and two sources entail it:
- Universal Principles, quoted under COLOR-8, p.226 Mechanism: a main colour is a claim of identity; the same indigo on every generated product claims a kinship between products that share none.
- About Face, quoted under COLOR-3: accents exist to "emphasize important information" (Ch17, p.423). Mechanism: a gradient from purple to blue spends two hues on decoration and tells the reader nothing.
- Convergence: a main colour that could be guessed before the brand was read is nobody's choice; the reader sees the tool that made the screen, not the product.
**Objective test.** Read the hue of the main action colour and of the largest coloured field: a hue in the indigo to violet band (about 235° to 280°, e.g. `#6366F1` at 239° or `#8B5CF6` at 258°) passes ONLY when the brand record or the design lock names that colour. A two-stop gradient between purple and blue = fail unless the lock names it (a showcase page; on an app screen CRAFT-5 keeps panels, buttons and text flat `[derived]`). When the brand's colours are known, the main colour IS one of them. The accent is the brand's own colour at the brand's value `[derived]`; a second fully saturated colour beside it = fail: state colours and every other colour are muted (CRAFT-7). The one filled button takes the brand colour `[derived]` (the confirmation of a destructive act takes the danger colour: AFFORD-10); when white text does not hold 4.5:1 on it, the fill takes the next darker step of the brand's scale and the brand value stays for marks (COLOR-6). Cyan or neon ink on a ground under about 10 percent lightness is a default hue too `[derived]`. It passes only when the brand record or a lock line names it. The primary fill is a style setting of the design record `[derived]`; its default is the darker-step sentence above. Bright, where picked, keeps the brand at full value with dark ink text. Dark-theme light, where picked, takes the lightest ramp step with dark text; the accent stays for selection and one figure. In every value the label on the fill holds 4.5:1.
**✗ WRONG.** `#6366F1` buttons on a lavender gradient, for a product whose brand is green. A cyan glow on black for a bakery whose brand is warm red.
**✓ RIGHT.** The brand's own colour on the one filled button, flat; or violet because the brand record says violet. Cyan on near-black because the record names it as the dark twin of the picked look. A bright cyan fill with dark ink text because the record picks the bright primary fill.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗** Indigo or violet as the main colour AND a purple-to-blue gradient, with no brand record or lock naming either `[derived]`.
- **3** — One of the two, unexplained: a main colour of the default band, or a purple-to-blue gradient `[derived]`.
- **5 — THRESHOLD:** The main colour is one of the brand's colours, or the design lock names it; no unexplained purple-to-blue gradient *(source: Universal Principles p.226)* `[derived]`.
- **6** — + every other accent on the screen is a brand colour or a status colour with one job (COLOR-8) *(source: Universal Principles p.226)* `[derived]`.
- **7** — + fills are flat: no gradient carries the main colour on a panel, a button or text of an app screen (CRAFT-5) `[derived]`.
- **8** — + tints and hover steps are steps of the brand's own scales (COLOR-2), none borrowed from a default palette `[derived]`.
- **9** — + the same main colour on every screen of the app (XCON-1) `[derived]`.
- **10 — ✓** With the name hidden, the colours alone point to this brand and to no generator `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by COLOR-3 (high) and COLOR-8 (med).

### COLOR-12 — A dark theme is composed, not inverted [derived]
**Rule.** A dark theme is composed, not inverted. Every colour token has a light and a dark value, and each surface and text pair is checked in the dark. It applies where the design record picks dark or both for its theme modes; light is the default `[derived]`.
**Grounding.** Derived: no book states it; six outside sources state its parts (unslop, impeccable, taste-skill, Emil Kowalski, Vercel agent-skills, dashboard-design-skill). COLOR-6 entails the core: a pair measured only in light is unmeasured in dark. Credit: Damir Sokolovsky (unslop, CC BY 4.0) where a sentence is adopted.
**Objective test.** (a) No hard-coded colour outside the token file; every token has a light and a dark value. (b) Each elevation step has its own surface tone, lighter as it rises: page, card, panel and popover are never one near-black band. (c) Depth comes from surface steps and hairlines more than from shadows. (d) Every text pair is measured again in the dark (COLOR-6): 4.5:1 for normal text. (e) Light text on dark takes a little more line height and tracking, and a thin face one weight step more. (f) Every logo and image stays visible on both grounds. (g) The page sets `color-scheme` and a `theme-color` per scheme; a native select stays readable. (h) The first paint shows the stored theme, with no light frame. (i) One page holds one theme; a dark band is a ground token, not a switch. Theme modes are a style setting of the design record `[derived]`. Light is the default; the other values are dark, and both (every screen drawn as light and dark twins). The record picks the value from one sentence of the use scene: who, where, under what light. A theme picked by category alone ("fintech is dark") = flag. The dark twin of a picked look is a near-black blue-grey with the same accent; COLOR-10 leaves its ground to this rule. (j) One mechanism switches the theme throughout: the system setting alone when no toggle exists, or a class on the root when people can override it, or a paired-value function; the approaches are never mixed. The person's choice has the values light, dark and system; when none is made the page follows the system; the choice is saved under a single key and applied as a class on the root. All semantic colours live in one collection with one mode per theme, so one switch changes every colour at once.
**✗ WRONG.** Dark mode made by inverting the light tokens: four near-black layers, a logo that vanishes, a white flash on reload. A theme chosen dark because the product is a finance app.
**✓ RIGHT.** A near-black blue-grey page, each layer one step lighter, the same accent, the logo in its light variant. The record says: traders at night on a second screen, so both themes, with dark first.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** Dark made by inverting the light tokens: layers merge into one band, a logo vanishes, or a text pair fails in the dark `[derived]`.
- **3** every token has a dark value, but surfaces still form one near-black band or one text pair fails in the dark `[derived]`.
- **5 — THRESHOLD:** every token has a light and a dark value, and every text pair holds 4.5:1 in the dark. Each elevation step has its own tone, and the record holds the scene sentence `[derived]`.
- **7** + depth comes from surface steps and hairlines; every logo and image stays visible; the page sets its colour scheme and theme colour `[derived]`. one switching mechanism, and a choice of light, dark or system that follows the system by default and is saved under a single key *(source: jakubkrehel/skills, wshobson/agents, figma/mcp-server-guide)*.
- **10 — ✓** + the first paint shows the stored theme, and light text is eased for dark. The dark screen reads composed, with the same accent as the light one `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. N/A where the theme modes setting stays light.
**Weight.** high (3): derived principle; seeded by COLOR-6 (high): a dark look judged only by light rules leaves every pair it never measured unchecked.

### COLOR-13 — Colour tokens named by role
**Rule.** A colour token is named for the role it plays, never for its hue, in one grammar with one word per concept (text, bg, border, accent). A semantic name holds no hue, no component and no step number, and primary stands for one meaning only. A token serves only the role it is named for and is never borrowed because its value happens to match; a role with no token gets a new one, and a token is minted only when it carries a meaning.
**Grounding.** Derived: no book states it; three outside sources state its parts (jakubkrehel/skills, pbakaus/impeccable, referodesign/refero_skill). `[derived]` Mechanism: a name that holds a hue breaks the day the hue changes, and a token borrowed for another role moves that role with it when its own role is restyled.
**Objective test.** (a) List the semantic colour tokens: count the names that hold a hue or a step number, target 0. (b) One grammar: every name follows one pattern, and two words for one concept (bg and background) = flag. (c) Count the tokens used for a role other than their own, target 0. (d) A token that carries no meaning of its own and has a single use = flag; a role with no token of its own = flag. Measured on the five versions of one screen, graded from 1.8 to 3: no version names a semantic colour token by its hue, so the rule does not separate the grades.
**✗ WRONG.** A token named light-blue used for a link and for a chart bar; a token named bg-2 beside background.
**✓ RIGHT.** Tokens named text, surface, border, accent; a new token for the chart bar when the role has none.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** semantic names hold hues or numbers throughout, and tokens are borrowed freely across roles `[derived]`.
- **5 — THRESHOLD:** no semantic name holds a hue, and no token is used outside its own role `[derived]`.
- **10 — ✓** + one grammar with one word per concept, and a token exists only where it carries meaning `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; a name by role lets a restyle change one place.

### COLOR-14 — Components take colour from tokens
**Rule.** A component takes its colour only through a role token or a theme class, never a literal hex value, a colour code or a palette step. Colours in code carry role names (text, surface, border), so one theme file restyles every component.
**Grounding.** Derived: no book states it; three outside sources state it (addyosmani/agent-skills, google-labs-code/stitch-skills, wshobson/agents). `[derived]` Mechanism: a literal colour inside a component is a second palette that no theme switch reaches.
**Objective test.** Search the component code for a hex value, an rgb or hsl call, a named colour and a palette step (blue with a number): count the hits outside the token file and the theme, target 0. Each colour in a component is a role name or a theme class. Measured on the five versions of one screen, graded from 1.8 to 3: literal colours outside the token block rise from 9 to 76 as the grade rises, so the rule does not predict the grade; it is kept for maintenance, never as a measure of the look.
**✗ WRONG.** A card that sets its border to a hex value and its text to a palette step.
**✓ RIGHT.** The same card with border-default and text-primary, both defined in the theme.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** literal colours stand in many components `[derived]`.
- **5 — THRESHOLD:** no literal colour in any component: every colour is a role token or a theme class `[derived]`.
- **10 — ✓** + every colour name in code is a role name, never a palette step, on every component `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; a literal colour escapes every theme switch.

### COLOR-15 — Colour names in tiers
**Rule.** Colour names come in tiers: raw primitives named by hue and step, then semantic tokens named by purpose, and a component tier only for a true exception. Components read the semantic tier only, never a primitive.
**Grounding.** Derived: no book states it; three outside sources state it (jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill, wshobson/agents). `[derived]` Mechanism: a semantic tier is the one place that maps a purpose to a value, so a rebrand or a theme edits the mapping and no component.
**Objective test.** Read the token file. (a) Primitives and semantic tokens stand in separate tiers, and a semantic token points at a primitive. (b) Count the components that read a primitive directly, target 0. (c) A component-tier token exists only for a case no semantic token covers. Measured on the five versions of one screen, graded from 1.8 to 3: no version holds two tiers of colour names, at every grade, so the rule does not separate the grades.
**✗ WRONG.** A button that reads blue-500 straight from the palette.
**✓ RIGHT.** The button reads accent; accent points at blue-500 in the token file.
**Crop.** none.
**Score — grounded ladder (0→10).**
- **0 — ✗:** one flat list of colours that components read in any form `[derived]`.
- **5 — THRESHOLD:** two tiers exist and no component reads a primitive `[derived]`.
- **10 — ✓** + a component tier appears only for a true exception, each with a stated reason `[derived]`.
Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface.
**Weight.** med (2): derived from outside sources; the tiers keep a restyle in one place.
