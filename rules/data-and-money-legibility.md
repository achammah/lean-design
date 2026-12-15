# Data & Money Legibility

Numbers must tell a story a scanning eye can follow — especially derived money (totals, rollups, coverage, net). Pillars: 2, 3.

---

### DATA-1 — Preattentive encoding makes the important value findable in constant time
**Rule.** Hue, brightness, saturation, size, position/alignment, orientation, shape, texture are processed before conscious attention; a table of uniform values forces linear reading (search ∝ N) — encode the values that matter on one preattentive channel so they pop in O(1).
**Grounding.** Designing Interfaces, p.436. The book's demonstrated exercise — "find the blue objects" among many red ones, p.436. The text contrast, p.437. The eight variables are given as a reference grid (Fig. 9-5, p.438). Mechanism: constant-vs-linear search time is the measurable difference between "the numbers feel flat" and a display that reads itself — preattentive channels shift outlier-finding from serial reading to parallel perception.
**Objective test.** In a table/dashboard of ≥20 same-class values, estimate how search time for an outlier scales with row count: if the only differentiator is reading each value in turn (search ∝ N, linear), preattentive encoding is absent — fail. If the exceptional value is coded via one of the 8 variables (hue, brightness, saturation, size, position/alignment, orientation, shape, texture), search is effectively O(1) — pass. Exceptional values styled identically to routine ones = fail. On an app screen `[derived]`: inside one table column or one list, the value that matters takes one weight step (TYPE-1) or the colour of a state that asks for an act (COLOR-3, with its second channel: COLOR-7); a larger size is not used inside one role. The rungs below read their examples of size with this reading.
**✗ WRONG.** A 70-row financial table renders every value in the same 12px black type; the one threshold-breaching value is discoverable only by reading all 70 rows in sequence.
**✓ RIGHT.** Out-of-threshold values rendered one weight step heavier or in a distinct color — they pop instantly regardless of table length.
**Crop.** DI-01 (Fig. 9-1/9-2 constant-time color search p.436; Fig. 9-3/9-4 linear-vs-constant via size p.437; Fig. 9-5 eight-variable grid p.438).
**Score (0–10 ladder).**
> - **0** — outlier/exceptional value discoverable only by reading every row in sequence; search time ∝ N *(source: Designing Interfaces p.436-437, Fig. 9-1–9-4)*.
> - **3** — a preattentive cue is used but weakly (e.g. a barely-larger font, <1.3× size ratio) so search stays closer to linear than constant *(Designing Interfaces p.437, Fig. 9-3/9-4)*.
> - **5 — THRESHOLD:** every exceptional/threshold-breaching value is encoded on ≥1 of the 8 preattentive variables (hue, brightness, saturation, size, position/alignment, orientation, shape, texture) strongly enough that search is effectively O(1) *(Designing Interfaces p.436-438, Fig. 9-5)*.
> - **6** — as 5, and no exceptional value is styled identically to routine values (no coverage gaps) *(Designing Interfaces p.436)*.
> - **7** — the encoding is consistent/systemized across the whole table or dashboard — every outlier class gets its own reliable cue *(Designing Interfaces p.438)*.
> - **8** — as 7, and the pop encoding stays selective (routine values remain quiet, roughly ≤10% of visible values carry it) so the exceptional ones keep winning *(Designing Interfaces p.436-438, [derived] selectivity corollary)*.
> - **9** — multiple reinforcing preattentive channels used at once for critical values (e.g. size + color; on an app screen the colour of its state with its word or icon `[derived]`) *(Designing Interfaces p.437, Fig. 9-4 pattern)*.
> - **10** — the reinforced encoding is verified to "pop" at any table length, in a 3-second glance, regardless of row count *(Designing Interfaces p.436-438)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** high (3) — Designing Interfaces marks it high for data-dense/dashboard surfaces.

### DATA-2 — One headline number; supporters subordinate and grouped
**Rule.** A data-dense region needs one dominant "most important number" (size/weight/position) with supporting figures visually subordinate and grouped next to their meaning. The headline figure is no template `[derived]`: a huge number over a small label with a row of small stats and an accent, repeated per tile by habit, is a mark of a default look (CRAFT-11); the figure earns its place with its history (DATA-3) or its derivation (DATA-7) beside it, at a size the type scale of the screen holds (TYPE-1). One figure leads per view, in ink `[derived]`; the figures of tiles keep the tile ratio and stay in ink; a figure takes a colour only as a state that asks for an act (COLOR-3).
**Grounding.** Krug: importance sets prominence, and logical relations are shown as visual relations plus visual nesting (pp.55–56); the extract's #29 applies this doctrine directly to numeric content — if the reader must read every number to find the story, the region fails the same don't-make-me-think test as prose, because every unresolved "wait, which number matters?" moment fills the thought balloon Krug's First Law forbids (p.29). Refactoring UI, p.48; in dense scan-heavy contexts (dashboards/specs) the LABEL may lead because the user hunts for it (p.51), elsewhere the datum stars while its label shrinks — the heart-rate card keeps "HEART RATE" small and light while "82 BPM" is large and bold (pp.48–52). Mechanism: hierarchy pre-processes the region so the eye lands on the story instead of reconstructing it.
**Objective test.** Identify the region's most task-important figure by task relevance: it must render at strictly greater size/weight/contrast than every other number in the region, and every supporting number sits under a heading or proximity cluster tying it to its meaning. If a reader must read every number to find "the story," fail. Additionally: ≥3 fields in the literal `Label: Value` pattern at equal weight = fail unless it is a spec table scanned BY label. `[derived]` A tile that holds only a big number, a small label and decoration, with neither a comparator nor a derivation, is the big-figure template: flag; three or more such tiles in a row = fail.
**✗ WRONG.** Revenue, Cost, Tax, Refunds, Net Profit — all 16px grey in one flat unlabeled row; the reader computes the hierarchy in their head. A row of four tiles, each a 48px number over a 10px label with an accent bar, and nothing that explains a number.
**✓ RIGHT.** "Net Profit $42,300" at 28px semibold; the four contributors smaller, grouped beneath with a visible how-we-got-here path; the figure sits in its tile beside its six-month history.
**Crop.** RU-01, RU-14.
**Score (0–10 ladder).**
> - **0** — all figures render at identical size/weight/contrast in a flat, unlabeled row; no headline figure exists *(source: Don't Make Me Think p.29,55-56, "flat Revenue/Cost/Tax/Refunds/Net-Profit row"; Refactoring UI p.48, "every piece of data given equal emphasis")*.
> - **2** — one figure is marginally larger but the difference is subtle enough to require a close look; grouping is absent *(Don't Make Me Think p.29)*.
> - **4** — ≥3 fields still run in literal equal-weight `Label: Value` form with no fix applied, even if a headline figure elsewhere is emerging *(Refactoring UI p.48-52, "Labels are a last resort")*.
> - **5 — THRESHOLD:** a headline figure clearly renders larger/bolder than every other number in the region on ≥1 of {size, weight, contrast}, AND no run of ≥3 fields sits in literal equal-weight `Label: Value` form (or the surface is a spec table scanned BY label — the sanctioned exception) *(Don't Make Me Think p.29; Refactoring UI p.48-52)*.
> - **6** — the headline figure wins on ≥2 of {size, weight, contrast} simultaneously, not just one *(Refactoring UI p.48-52, heart-rate card: "HEART RATE" small/light, "82 BPM" large/bold)*; no tile is the bare big-figure template (a number, a label, decoration, and nothing that explains the number) *([derived])*.
> - **7** — most supporting figures are grouped/labeled to show their relationship to the headline; one relationship remains unclear *(Don't Make Me Think p.29,55-56, "Things that are related logically are related visually")*.
> - **8** — every supporting number sits under a heading or inside a proximity cluster tying it to its meaning — zero floaters *(Don't Make Me Think p.55-56; Refactoring UI p.51, label-leads-in-scan-context exception correctly applied)*.
> - **9** — under a blur/3-second glance the eye lands on the headline figure first, with zero re-scanning needed *(Don't Make Me Think p.29, "First Law")*.
> - **10** — one figure unambiguously reads as "the story" via strictly greater size/weight/contrast, and every other figure is grouped/labeled to show how it contributes — matches the ✓ "Net Profit: $42,300" case *(Don't Make Me Think p.29,55-56; Refactoring UI p.48-52)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Krug's expert marks it high (frequent dashboard failure mode); Refactoring UI's hierarchy entry high; RU's label entry medium (minority).

### DATA-3 — Enforce comparisons; numbers without context are inert
**Rule.** Show related values, baselines, trends, before/after side by side; never force the user to remember and mentally reconstruct the comparison. A headline figure that moves over time shows its recent history beside it, and the point where a change began is marked on that history `[derived]`.
**Grounding.** About Face (Tufte's "enforce visual comparisons" grand principle applied), p.426. The cited case: a multi-stock chart lets a viewer see that two bank stocks move together and only loosely follow the index (Fig. 17-6 caption, p.426) — a judgment impossible from three separate single-line charts read in sequence. Mechanism: working memory cannot hold one chart while decoding another; co-presence is what makes correlation and good/bad judgments possible at all.
**Objective test.** Any standalone metric with zero comparator (prior period, target, peer, or trend) in the SAME view = flag. For related series, verify they render on one shared canvas/axis rather than in separate sequential views the user must page between. `[derived]` A headline figure that changes over time carries its recent history in view (a sparkline or a short series); where a change began, the onset is marked on it.
**✗ WRONG.** "Revenue: $482K" alone — good or bad? The user opens another report to know.
**✓ RIGHT.** "$482K ▲12% vs last month" with a 6-month sparkline inline; the sparkline marks the week the rise began.
**Crop.** AF-08 (Fig. 17-6, Google Finance multi-stock comparison, p.426).
**Score (0–10 ladder).**
> - **0** — a metric/value stands alone with zero comparator (no baseline, trend, prior period, peer) rendered in-view *(source: About Face p.426, "Revenue: $482K," nothing else)*.
> - **3** — a comparator exists but requires navigation/memory (a link to "view history" rather than inline) *(About Face p.426)*.
> - **5 — THRESHOLD:** every displayed metric carries ≥1 comparator (baseline, trend, prior period, or peer) rendered in the SAME view, without navigation *(About Face p.426)*.
> - **6** — the comparator is directly relevant — matched time window/like-for-like peer or unit, not just any number nearby *(About Face p.426)*.
> - **7** — related series that could be compared render on one shared canvas/axis rather than in separate sequential views the user must page between *(About Face p.426, Fig. 17-6)*.
> - **8** — as 7, and the comparator is present for every metric in the region, not just the headline one *(About Face p.426, [derived] extending the single-metric threshold to full coverage)*.
> - **9** — multiple related series/variables render together such that a relationship becomes visible that wouldn't be from separate views *(About Face p.426, Fig. 17-6, Barclays/UBS/S&P correlation)*; the history of a moving headline figure marks the onset of its change *([derived])*.
> - **10** — matches the ✓ tile exactly: an in-view trend delta (e.g. ▲12% vs last month) plus an inline sparkline, or the Google Finance multi-stock comparison standard *(About Face p.426)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — About Face marks it high for any data/dashboard surface.

### DATA-4 — Integrate; never dequantify; keep data honest
**Rule.** (a) Label in place — no separate legend round-trips; labels beat legends, legends beat axis-interpolation: pick the least indirection the density allows. (b) A gauge/bar/color supplements the numeral, never replaces it. (c) Show only data with quality/relevance/integrity — stale values never wear live-data authority. (d) `[derived]` A chart, a sparkline or a ring is drawn from a real figure and says it; a picture of data with no data behind it (a sparkline that follows no series, a ring at an invented share, a soft rounded block standing in for content) is decoration in the shape of data. Where a legend is needed, it sits inside its chart's own block.
**Grounding.** About Face, p.427. On dequantifying, p.428. On honesty, p.427. Designing Interfaces on the indirection ladder, p.445. Mechanism: each hop (mark → legend → meaning) is excise; a visual-only quantity forces estimation; stale data in live clothing spends trust.
**Objective test.** (a) Chart meaning fully decodable from on-mark/adjacent labels; more than 1 legend round-trip to identify one series = fail; ≤5–6 series → direct end-labels required; denser charts may use a legend but every entry must be unambiguously traceable to its mark (unique hue/shape pairing, no near-duplicate colors). (b) Any value rendered only as bar/ring/color with no adjacent numeral = fail. (c) Each displayed field maps to a consuming workflow/decision (zero-consumer fields flagged); possibly-stale values carry an "as of" marker; any value older than its own stated recency claim fails. (d) `[derived]` Each sparkline, ring and bar maps to a named figure of the product's data, readable as a numeral beside it or on demand (DATA-6); a data-shaped mark with no figure behind it = fail; a legend placed outside its chart's block = flag.
**✗ WRONG.** A 4-line chart identified only via a corner legend; a storage ring with no numbers; a cached "last login" rendered identically to real-time fields; a tile whose wavy sparkline follows no series.
**✓ RIGHT.** Lines end-labeled in place; "184 GB of 256 GB (72%)" at the ring's center; Last login: 3:14 PM (as of last night's sync) on the cached field; the tile's sparkline is the last 6 months of the figure beside it.
**Crop.** AF-08, UP-02.
**Score (0–10 ladder).**
> - **0** — a chart with ≥3 series decodable ONLY via a distant legend requiring repeated eye travel, OR any bar/gauge/ring/color-intensity value shown with zero accompanying numeral, OR stale data rendered with the same visual authority as live data and no "as of" marker *(source: About Face p.427 legend-as-excise; About Face p.428 dequantify; About Face p.427 integrity; Designing Interfaces p.445 labels-vs-legends)*.
> - **3** — a legend exists but is partially redundant (some series color-coded near their data, others not), OR a gauge's numeral exists but is buried behind hover/a secondary screen, OR only 1-2 fields show the no-consumer/staleness problem *(About Face p.427-428)*.
> - **5 — THRESHOLD:** chart meaning is decodable from what's rendered on/adjacent to each element with at most one required legend glance (≤5–6 series directly end-labeled, or a denser chart's legend entries are unambiguously traceable via unique hue/shape pairing); every gauge/bar/ring value has an adjacent numeral; every displayed field has an identified consumer and any possibly-stale value carries an "as of" indicator *(About Face p.427-428; Designing Interfaces p.445)*.
> - **6** — as 5, and the numeral is prominent and co-located (legible at the same glance as the visual, not just "somewhere nearby") *(About Face p.428)*; every sparkline, ring and bar is drawn from a real figure *([derived])*.
> - **7** — every series/element is directly labeled at or beside its data, zero separate legend box needed; stale values are visually de-emphasized relative to live ones (not just labeled) *(About Face p.427-428)*.
> - **8** — as 7, plus zero near-duplicate legend colors/shapes anywhere a legend is still used, and every field maps to a documented persona/workflow decision *(About Face p.427; Designing Interfaces p.445)*.
> - **9** — the number is integrated INTO the visual itself (e.g. printed at a ring's center), and all shown fields map to an actual decision/action a documented persona takes *(About Face p.428, "184 GB of 256 GB used (72%)")*.
> - **10** — full integration of text, graphics, data, input, and output in one display — no decode step exists anywhere, matching the ✓ integrated tally/gauge/freshness case in full *(About Face p.427-428, Fig. 17-7)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — experts split 2–2 (About Face's integrate + don't-dequantify entries high; About Face's quality/integrity entry and Designing Interfaces' labels/legends entry medium); high chosen because the two high lines govern sub-rules (a) and (b), which carry 6 of the 10 points.

### DATA-5 — Order is a legibility decision
**Rule.** A default sort can hide the story (alphabetical) or surface it (magnitude/severity/recency); choose deliberately and offer resort where the data holds multiple stories.
**Grounding.** Designing Interfaces' Texas cancer-data pair: sorted alphabetically, the data prompts no interesting questions (p.441); resorted numerically, the graph raises real questions, such as why one city ranks first (pp.441–442). Mechanism, p.442 — order determines which comparisons are physically adjacent, so the default sort silently chooses which questions the display can raise.
**Objective test.** Table/chart ≥10 rows with a primary quantitative metric: a sort control exists on at least that metric's column; arbitrary/alphabetical default order (where the data isn't alphabetically meaningful and a magnitude order would surface the finding) with no resort control = fail.
**✗ WRONG.** City metrics locked alphabetical with no sort control — extremes and outliers scattered invisibly through the list.
**✓ RIGHT.** Click-to-sort numeric ordering putting the outliers adjacent at top/bottom, surfacing the Galveston-class question instantly.
**Crop.** DI-04 (Fig. 9-7 alphabetical vs. Fig. 9-8 numeric, pp.441–442).
**Score (0–10 ladder).**
> - **0** — a ≥10-row quantitative table has a fixed, non-meaningful default order (e.g. alphabetical) and no sort control at all *(source: Designing Interfaces p.441, city-metrics-table ✗)*.
> - **3** — a sort control exists but only for a non-primary column, or is hidden/hard to discover *(Designing Interfaces p.441)*.
> - **5 — THRESHOLD:** a sort control exists for at least the numeric column of primary interest *(Designing Interfaces p.441-442)*.
> - **6** — the default order itself is chosen deliberately — magnitude/severity/recency to surface the finding, or alphabetical only where lookup-by-name IS the task *(Designing Interfaces p.441, "doesn't lead you to ask interesting questions")*.
> - **7** — sorting the primary metric puts the extremes/outliers adjacent at top/bottom within the first screenful (not split across pagination/grouping) *(Designing Interfaces p.441-442, Fig. 9-8, Galveston example)*.
> - **8** — multiple columns are sortable, with clear visual feedback on current sort direction/column *(Designing Interfaces p.442)*.
> - **9** — sorting surfaces genuine outliers/relationships immediately, and where the data holds multiple stories ≥2 columns are combinably sortable *(Designing Interfaces p.442, "lets users make different kinds of comparisons")*.
> - **10** — matches the ✓ click-to-sort case exactly: numeric ordering puts outliers adjacent at top/bottom, surfacing the Galveston-class question instantly, across every re-sortable dimension the data holds *(Designing Interfaces p.441-442, Fig. 9-7/9-8)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Designing Interfaces: high specifically for exploratory data tables, low for short fixed lists → med overall.

### DATA-6 — Detail on demand keeps the overview clean; filters live and in context
**Rule.** Exact values/slices go behind hover/tap/selection (datatip, spotlight); permanently labeling everything is noise, NO route to precision equally fails. Search/filter over data is interactive, iterative, contextual, and combinable.
**Grounding.** Designing Interfaces: Datatips/Data Spotlight patterns (Ch.9) — spotlight dims all but the pointed-at slice. The four filter-quality criteria, pp.444–445. The ski-trail map case, p.444 — filters toggled live, in place. Mechanism: precision-on-demand resolves the label-clutter vs. no-precision dilemma; in-context filtering preserves the user's mental frame across refinements.
**Objective test.** Data-dense view: (a) a hover/tap/selection route to exact values exists; (b) permanent all-values labeling = noise flag; (c) filter UI scores 4/4 on the criteria — results update without degrading keystroke responsiveness, a result set can be progressively narrowed without restarting, matches shown in context of surrounding data (not a blank results page), and at least one AND/OR/negation combination of ≥2 conditions is supported. One-condition-at-a-time, context-discarding reloads, or keystroke-lagging filters are gaps.
**✗ WRONG.** A map labeling every point permanently; a search allowing price OR bedrooms but never both, each search reloading to a blank page, every keystroke stuttering the input.
**✓ RIGHT.** Clean overview + datatips on hover; multiple filter toggles narrowing the same view in place, instantly.
**Crop.** DI-11 (Fig. 9-10 ski-trail map, p.444).
**Score (0–10 ladder).**
> - **0** — fails ≥3 of the 4 filter-quality items (interactive/iterative/contextual/complex) — single-condition-only filters, full page reload per search, stuttering keystrokes; AND/OR every point permanently labeled with no precision-on-demand route *(source: Designing Interfaces p.444-445, property-search ✗)*.
> - **3** — meets 1–2 of the 4 filter items (e.g. fast but not combinable, or combinable but not contextual); a precision route exists for some marks only *(Designing Interfaces p.444)*.
> - **5 — THRESHOLD:** meets 3 of the 4 filter-quality items; a hover/tap/selection route (datatip/spotlight) reveals exact values on every dense mark *(Designing Interfaces p.444-445)*.
> - **6** — no permanent all-values labeling remains — labels appear on demand or only on key values, leaving the overview clean *(Designing Interfaces Ch.9, datatip/spotlight pattern)*.
> - **7** — all 4 filter-quality items are met (interactive, iterative, contextual, complex) *(Designing Interfaces p.444-445)*.
> - **8** — as 7, and active filters are displayed and individually removable, not only clearable wholesale *(Designing Interfaces p.444-445, [derived] filter-state legibility corollary)*.
> - **9** — all 4 items met AND demonstrated live/instantly with zero perceptible lag even under combined multi-condition filters *(Designing Interfaces p.444, ski-trail map, Fig. 9-10)*.
> - **10** — matches the ✓ case exactly: a clean overview with datatips on hover, plus multiple filter toggles narrowing the same view in place, instantly, with legible removable filter state *(Designing Interfaces p.444, Fig. 9-10)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces marks the filter criteria high for any search/filter-bearing product.

### DATA-7 — Derived money must show its arithmetic [derived]
**Rule.** When one figure is computed from others (net payable from estimate − exclusions − deductible against coverage), the display makes the derivation traceable: a visible tally structure (operands → operations → result), grouped as one unit, ordered as the computation runs, the result as the headline. Peer-chip scatter forces the user to do the accounting in their head — displaced complexity.
**Grounding.** Derived, four-book convergence. About Face, p.426, legends-as-excise (p.427), and the numbers themselves must stay on display (p.428) — related money values must sit together, labeled in place, fully quantified. Laws of UX (Tesler), p.108, quoted from Saffer 2006; statement p.107, Gmail absorption example p.110 — arithmetic the system already performed must not be re-performed by the reader. Krug: every unresolved "how do these tally?" moment is the think-tax his First Law forbids (p.29), and data legibility is hierarchy + grouping: "Things that are related logically are related visually" (pp.55–56). Designing Interfaces, p.218 and sorting puts different points side by side and allows new comparisons (pp.441–442) — grouping and ordering ARE meaning. Convergence: no single book states the money-tally form, but comparison-enforcement + complexity-absorption + hierarchy/grouping + order-as-meaning jointly entail it.
**Objective test.** (a) Every displayed derived figure: its operands and operations are visible in one grouped unit, ordered as the computation runs, result terminal and dominant (headline weight per DATA-2). (b) Sum-reconciliation check: the visible components arithmetically reconcile to the stated total (compute it), or the discrepancy is explained inline — a total whose visible parts don't sum to it with no inline explanation = fail. (c) The related money values share one region (LAY-10), never scattered as equal-weight chips across the view.
**✗ WRONG.** 1,580 / 2,500 / 2,000 / 500 as four disconnected equal-weight chips in different corners — the user reverse-engineers the arithmetic and can't tell if the numbers even reconcile.
**✓ RIGHT.** A tally block: estimate 2,500 → covered cap 2,000 → − deductible 500 → **net payable 1,580**, each line labeled, the mismatch (500 excluded) stated inline; components sum to the headline.
**Crop.** AF-08 (comparison/integration anchor), DI-01 (headline pop).
**Score (0–10 ladder).** ([derived] — four-book convergence; no single book states the money-tally form directly)
> - **0** — the derived figure's operands/values render as disconnected equal-weight chips scattered across the view, with no visible tally structure — the reader must reverse-engineer the arithmetic *(source: [derived] from Krug p.29,55-56 flat-hierarchy failure; About Face p.426-428 comparison/integration; Designing Interfaces p.218,441-442 grouping/ordering-as-meaning)*.
> - **2** — some operands are shown but ≥1 is left implicit, AND/OR the visible components don't reconcile to the stated total with no inline explanation *(Laws of UX — Tesler p.107-110, unabsorbed complexity pushed onto the reader)*.
> - **5 — THRESHOLD:** every operand and operation of the derived figure is visible in one grouped tally structure, all related money values share one region, and the visible components arithmetically reconcile to the stated total (or a discrepancy is explained inline) *(Designing Interfaces p.218 "grouped items look related"; About Face p.428)*.
> - **6** — the tally lines run in the order the computation runs (inputs → adjustments → result terminal), not shuffled *(Designing Interfaces p.441-442, "order determines which comparisons are physically adjacent")*.
> - **7** — the result is the terminal line rendered at strictly greater weight than its operands (headline weight per DATA-2), not a visual peer *(Krug p.55-56)*.
> - **8** — all related money values sit in exactly one grouped region with zero related figures sitting elsewhere on the view *(Designing Interfaces p.218)*.
> - **9** — the arithmetic is fully absorbed by the system and shown, not re-performed by the reader — the tally reads as pre-computed, per Tesler's complexity-conservation standard *(Laws of UX — Tesler p.107-110)*.
> - **10** — matches the ✓ tally block exactly: estimate → covered cap → deductible → net payable, each line labeled, mismatch stated inline, components sum to the headline, headline dominant *(About Face p.426,428; Krug p.29,55-56; Designing Interfaces p.218,441-442; Laws of UX — Tesler p.107-110)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — the convergent sources score high (Laws of UX marks Tesler high; Krug marks the numbers-hierarchy doctrine high); derived money on data surfaces is the doc's title failure mode.

### DATA-8 — Numeric formatting is a system
**Rule.** Right-align numeric columns (decimals stack); consistent precision, units, currency notation everywhere; related data may share one hierarchical cell to cut column count.
**Grounding.** Refactoring UI, p.130. On columns, p.244. Mechanism: a fixed decimal position turns magnitude comparison into a purely visual length/alignment read; merged hierarchical cells (name+role, amount+type) cut column count without losing data.
**Objective test.** `text-align: right` on all currency/quantity/percent columns (decimal points align vertically row to row); one precision and one unit/currency notation per column (mixed 2dp/0dp in one column = fail); any table where some columns hold naturally related atomic fields (amount+type, name+role) is a restructuring candidate — pair them into one hierarchical cell.
**✗ WRONG.** A left-aligned price column with mixed 2dp/0dp precision — decimals fall at inconsistent positions, comparison requires reading every value.
**✓ RIGHT.** Right-aligned, uniform precision, decimals stacked; "amount + type" merged as one two-line hierarchical cell.
**Crop.** RU-21, RU-11.
**Score (0–10 ladder).**
> - **0** — a numeric table column is left- or center-aligned (decimals don't line up), with mixed precision in ≥2 columns *(source: Refactoring UI p.130)*.
> - **3** — some numeric columns are right-aligned but ≥1 remains left/center-aligned, or exactly one column mixes precisions (e.g. 2dp and 0dp) *(Refactoring UI p.130)*.
> - **5 — THRESHOLD:** every currency/quantity/percent column is right-aligned with decimals stacking vertically row to row, and one precision holds per column everywhere *(Refactoring UI p.130)*.
> - **6** — one unit/currency notation holds per column (symbol placement, thousands separators consistent) — no mixed notation within a column *(Refactoring UI p.130, [derived] notation-consistency corollary)*.
> - **7** — candidate hierarchical-cell pairs (naturally related atomic fields, e.g. amount+type, name+role) are identified and some are merged where the column needn't be sortable *(Refactoring UI p.244)*.
> - **8** — all obvious hierarchical-cell pairs are merged, cutting column count without losing data *(Refactoring UI p.244)*.
> - **9** — right-alignment, precision, and notation consistency hold across every table in the product, not just the one audited *(Refactoring UI p.130,244, [derived] product-wide extension)*.
> - **10** — matches the ✓ case exactly: right-aligned, uniform precision, decimals stacked, plus "amount + type" merged as one two-line hierarchical cell *(Refactoring UI p.130,244)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — both Refactoring UI source entries (alignment; grid/column restructuring) are marked medium.

### DATA-9 — Redundant coding for critical distinctions
**Rule.** Status/severity/category that matters gets ≥2 channels (color + icon + text); a hue-only distinction is fragile and less legible for everyone.
**Grounding.** Designing Interfaces, p.438, Fig. 9-6 — the grouping survives grayscale, print, and colorblindness. Universal Principles, p.204. Mechanism: two independent channels mean loss of any one (colorblindness, grayscale, screenshot, glare) leaves the distinction intact. Full mechanics → COLOR-7.
**Objective test.** Grayscale-simulate every status/severity pair: still distinguishable, or fail. For any chart distinguishing ≥3 categorical series, count independent encoding channels per series — color alone = 1 = fail for distinctions that matter; ≥2 channels (hue + shape / hue + line-style / color + icon + label) = pass.
**✗ WRONG.** Red-vs-green severity dots only — identical in grayscale and to a colorblind reviewer.
**✓ RIGHT.** Icon + text label per status, with colour on the statuses that ask for an act; grayscale-safe.
**Crop.** DI-10 (Fig. 9-6, pp.438–439).
**Score (0–10 ladder).**
> - **0** — a critical value/state (or a ≥3-categorical-series chart) relies on hue alone; grayscale/colorblind simulation collapses it into indistinguishable marks *(source: Designing Interfaces p.438, single-channel scatter; Universal Principles p.204,233-238)*.
> - **3** — a second channel exists but is inconsistently applied — some series/values get a distinct shape or icon, others share one *(Designing Interfaces p.438; Universal Principles p.233-238)*.
> - **5 — THRESHOLD:** every critical status/severity/category distinction is carried by ≥2 independent channels (hue+shape, hue+line-style, or color+icon+text), and grouping/distinction survives a grayscale check *(Designing Interfaces p.438, Fig. 9-6; Universal Principles p.233-238)*.
> - **6** — every ≥3-categorical-series chart specifically uses ≥2 channels per series, not just isolated status values *(Designing Interfaces p.438-439, Fig. 9-6)*.
> - **7** — the redundant channel is chosen for maximal legibility — high-contrast shapes/icons/line-styles, not near-identical glyphs *(Designing Interfaces p.438)*.
> - **8** — threshold met with ≥2 independent DIVERSE (not homogeneous) encodings for every critical value across the whole product, not just one screen *(Universal Principles p.204,233-238)*.
> - **9** — full multidimensional encoding as in the book's own reference case — position + hue + redundant shape all legible together, verified in both color and grayscale *(Designing Interfaces p.438, Fig. 9-6)*.
> - **10** — matches the book's own "Super Cow" diverse-redundancy standard — every genuinely critical path/value verified by simulating loss of each single channel, icon+text throughout, with colour where the state asks for an act *(Universal Principles p.204,233-238)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** high (3) — Designing Interfaces and Universal Principles both mark it high.

### DATA-10 — Small multiples: repeat one consistent chart, never rescale per panel
**Rule.** To show more dimensions than one plot holds, repeat a small identical chart across a labeled grid — identical size, axis scale, encoding; per-panel auto-scaling manufactures fake visual differences.
**Grounding.** Designing Interfaces, p.466, quoting Tufte, p.466. Craft requirement, p.467; and users must see which data dimension varies across the panels (p.467). Mechanism: the grid IS the comparison — any per-panel variation in scale or encoding injects a visual difference that carries no data, corrupting every cross-panel read.
**Objective test.** Every panel shares one y-axis range, identical size, and one encoding — any panel independently auto-scaled or differently colored than its siblings = defect; row/column headers state which dimension varies across which grid axis, or fail.
**✗ WRONG.** 12 panels each auto-scaled — two panels with wildly different absolute ranges rendered visually identical.
**✓ RIGHT.** One fixed y-range and one styling across all 12, dimension labels on rows/columns; a taller bar is genuinely larger.
**Crop.** DI-12 (Fig. 9-26/9-27, pp.467–468).
**Score (0–10 ladder).**
> - **0** — panels in a small-multiples grid use inconsistent axis scales/encodings, manufacturing fake visual differences *(source: Designing Interfaces p.467, auto-scaled-12-panel ✗)*.
> - **3** — axis scales are consistent but panel sizing/styling varies slightly — not a fully clean repeated unit *(Designing Interfaces p.467)*.
> - **5 — THRESHOLD:** all panels share identical size, one shared axis scale, and one encoding *(Designing Interfaces p.466-467)*.
> - **6** — no visual difference across panels carries meaningless variation — decorative per-panel drift is eliminated *(Designing Interfaces p.467, "eliminate the visual differences that don't mean anything")*.
> - **7** — row/column headers state which data dimension varies across which grid axis *(Designing Interfaces p.467)*.
> - **8** — as 7, and the labeling is unambiguous — no guessing which dimension varies on which axis *(Designing Interfaces p.467)*.
> - **9** — the grid demonstrably enforces comparison of changes/differences the way Tufte's small-multiples doctrine intends — the bigger story reads across panels at a glance *(Designing Interfaces p.466, quoting Tufte)*.
> - **10** — full Tufte-grade small multiples: consistent panels, clear axis labeling, AND an additional encoded dependent variable (e.g. color) layered on top without breaking comparability *(Designing Interfaces p.466-468, Fig. 9-26/9-27)*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — Designing Interfaces marks it medium (applies only to multi-panel comparative dashboards).

### DATA-11 — The chart type follows the data [derived]
**Rule.** The chart type follows the question the data answers: a change over time is a line, a comparison between items is bars, a share of a whole is a pie or a donut with at most 5 parts. A chart that carries more series than a reader can follow is split (DATA-10); a chart with no data yet says so and says what will fill it. The marks of data are neutral `[derived]`: bars, meters, ticks, counts and figures are ink and grey; one bar, one point or one meter takes a colour only when it is the fact that asks for an act: the accent, or the colour of its state when the exception is a state (over its limit, late, too weak); several hues stand only for categories that the reader must name (COLOR-8). A meter or a progress bar is a thin strip: a faint track and a fill in ink, coloured only as that one mark.
**Grounding.** Derived, three-quote convergence. About Face, quoted under DATA-3, p.426 — each chart type makes one comparison physical (a slope, a length, an angle), and the wrong type hides the comparison the data holds. Designing Interfaces, quoted under DATA-10, p.467 — a pie of nine thin slices and a chart of twelve crossing lines draw differences that no reader can rank. About Face, quoted under DATA-4, p.427 — an empty chart frame shows that a chart is possible, not a fact. Convergence: no single book states the rule as one; owner feedback named it, and the three jointly entail it.
**Objective test.** (a) Name the question each chart answers: change over time → a line; comparison between items → bars; share of a whole → a pie or a donut with ≤5 parts (more parts → bars, or the small ones grouped as one named part). A type that hides its question (a pie for a trend, a line across categories that have no order) = fail. (b) A chart whose series cannot be told apart at a glance (more than 5–6 lines that cross) is split into small multiples (DATA-10). (c) A chart with no data shows a plain statement and what will fill it, never an empty frame and never invented points. (d) `[derived]` Marks of data in a colour that asks for no act = fail: bars, meters, ticks, counts and figures are ink and grey, and several hues stand only for named categories, each with its label; the one mark that asks for an act takes the accent, or the colour of its state when the exception is a state (a meter over its limit, a password too weak), never the accent in place of that state colour. (e) `[derived]` Grid lines sit at the strength of a divider, clearly under the 3:1 that the data marks hold. (f) `[derived]` A data mark is a flat fill: a gradient of two colours, a glow or any effect drawn over the data = fail; CRAFT-5 names the one gradient that is allowed.
**✗ WRONG.** A donut of 9 slices for monthly revenue; an empty axis frame on a new account. One colour per bar in a chart of a single series; a red meter on every line of a list.
**✓ RIGHT.** A line across the 12 months; on the new account, No sales yet. The first order draws this chart. Grey bars with the one late month in the alert colour; thin meters in ink, the single one over its limit in the alert colour.
**Crop.** none.
**Score (0–10 ladder).** ([derived] — no single book states the rule directly)
> - **0** — a chart type that hides its question (a pie for a trend, a line across categories with no order), OR a pie or donut with more than 5 parts, OR an empty chart frame *([derived])*.
> - **3** — the type fits, but one chart carries more series than a reader can tell apart *([derived])*.
> - **5 — THRESHOLD:** every chart's type fits its question (a line for change over time, bars for a comparison, a pie or donut for a share of ≤5 parts); no empty chart frame *([derived])*.
> - **6** — an overloaded chart is split into small multiples (DATA-10) *([derived])*.
> - **7** — a chart with no data states it and says what will fill it *([derived])*.
> - **8** — the parts of a share beyond five are shown as bars or grouped as one named part *([derived])*.
> - **9** — the question each chart answers is its title or its first label *([derived])*.
> - **10** — every chart on the surface passes every check of the test: the type, the count of parts and series, the empty state, the titled question, and the neutral marks, quiet grid lines and flat fills of checks (d) to (f) *([derived])*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under 5 `[derived]`.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by DATA-3 (high) and DATA-10 (med).

### DATA-12 — Content is real or shaped like the product [derived]
**Rule.** A screen is designed and shown with the product's own content: its real name, realistic records with values and units, the item count of a real account, counts that add up, and ONE state worth seeing (an alert, a late item, an empty result). Sample data is shaped like the product's world. It is never filler (lorem text, three identical rows, "Item 1", "Test user", a stock sample name), and never a detail invented to look specific (a batch number, a percentage nobody measured): a field with no value stays empty.
**Grounding.** Derived, three-quote convergence. About Face, quoted under DATA-4, p.427 — an invented figure is poor-quality information by construction, and one found false makes the reader doubt the real ones. About Face, quoted under DATA-7, p.428 — counts that do not add up and rows that repeat show that no number stands behind the display. Designing Interfaces, quoted under DATA-5: "doesn't lead you to ask interesting questions" (p.441) — filler raises no question: a design judged on three identical rows was never tried on the case that breaks it (the longest name, the late item, the empty result). Convergence: no single book states the rule as one; owner feedback named it, and the three jointly entail it.
**Objective test.** (a) Every name, value and label on the screen belongs to the product's world: real or realistic names, values with their units, dates that fit. (b) Counts reconcile: a total equals the sum of the rows shown, or states the rest ("12 of 240"). (c) A list shows the item count of a typical account, not three rows. (d) One state worth seeing is on the screen (an alert, a late item, an empty result). (e) Filler = fail: lorem text, "Item 1", "Test user", repeated rows, a stock sample name of the checklist `machine-made-marks.md` (in this folder). (f) No invented specific: every figure is given by the brief or marked as sample data, and a field with no value is empty.
**✗ WRONG.** A customer list of three rows under stock sample names, a total of 1,240 above rows that sum to 310, and a badge "3x faster" that nobody measured.
**✓ RIGHT.** Forty rows with the names, amounts and dates of the product's own world, one of them late and marked, a total that equals the rows, and an empty note field left empty.
**Crop.** none.
**Score (0–10 ladder).** ([derived] — no single book states the rule directly)
> - **0** — filler stands as content (lorem text, "Item 1", three identical rows), OR a figure was invented to look specific *([derived])*.
> - **3** — the content is shaped like the product, but a stock sample name remains or the counts do not reconcile *([derived])*.
> - **5 — THRESHOLD:** names, values with units and labels of the product's own world; counts reconcile; no filler and no invented specific *([derived])*.
> - **6** — a list shows the item count of a typical account *([derived])*.
> - **7** — one state worth seeing is on the screen (an alert, a late item, an empty result) *([derived])*.
> - **8** — the hard cases are in the sample: the longest name, the largest amount, a missing value left empty *([derived])*.
> - **9** — every figure traces to the brief or is marked as sample data *([derived])*.
> - **10** — a user of the product, shown the screen, finds nothing that could not stand in their own account *([derived])*.
> Score = highest rung whose condition + all below hold. N/A if no instances on the surface.
**Weight.** med (2) — derived principle with no direct expert weight line; seeded by DATA-4 (high) and DATA-7 (high); set at med until a review run shows its effect on the scores.
