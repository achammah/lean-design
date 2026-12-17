import DesignRules.Basic

/-! The rule file `data-and-money-legibility.md` as source. -/

namespace DesignRules.Lib.DataAndMoneyLegibility
open DesignRules

def prose1 : Block := .prose [
  [.text "# Data & Money Legibility"],
  [],
  [.text "Numbers must tell a story a scanning eye can follow — especially derived money (totals, rollups, coverage, net). Pillars: 2, 3."],
  [],
  [.text "---"],
  []
]

def DATA_1 : Rule := {
  id := .DATA_1
  title := "Preattentive encoding makes the important value findable in constant time"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Hue, brightness, saturation, size, position/alignment, orientation, shape, texture are processed before conscious attention; a table of uniform values forces linear reading (search ∝ N) — encode the values that matter on one preattentive channel so they pop in O(", .val .dataSearchOrder 0 [.num 0], .text ")."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces, p.436. The book's demonstrated exercise — \"find the blue objects\" among many red ones, p.436. The text contrast, p.437. The eight variables are given as a reference grid (Fig. 9-5, p.438). Mechanism: constant-vs-linear search time is the measurable difference between \"the numbers feel flat\" and a display that reads itself — preattentive channels shift outlier-finding from serial reading to parallel perception."] },
    { kind := .test, label := "Objective test.",
      head := [.text " In a table/dashboard of ", .val .dataOutlierTableMinValues 0 [.sep "≥", .num 0], .text " same-class values, estimate how search time for an outlier scales with row count: if the only differentiator is reading each value in turn (search ∝ N, linear), preattentive encoding is absent — fail. If the exceptional value is coded via one of the ", .val .dataPreattentiveVariables 0 [.num 0], .text " variables (hue, brightness, saturation, size, position/alignment, orientation, shape, texture), search is effectively O(", .val .dataSearchOrder 0 [.num 0], .text ") — pass. Exceptional values styled identically to routine ones = fail. On an app screen `[derived]`: inside one table column or one list, the value that matters takes one weight step (", .ref .TYPE_1, .text ") or the colour of a state that asks for an act (", .ref .COLOR_3, .text ", with its second channel: ", .ref .COLOR_7, .text "); a larger size is not used inside one role. The rungs below read their examples of size with this reading. `[derived]` In a comparison table (plans or options side by side), the best value of each row is set one weight step heavier and the cells carry no fills: a rainbow of cell fills = fail (", .ref .TABLE_5, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 70-row financial table renders every value in the same 12px black type; the one threshold-breaching value is discoverable only by reading all 70 rows in sequence."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Out-of-threshold values rendered one weight step heavier or in a distinct color — they pop instantly regardless of table length."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-01 (Fig. 9-1/9-2 constant-time color search p.436; Fig. 9-3/9-4 linear-vs-constant via size p.437; Fig. 9-5 eight-variable grid p.438)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — outlier/exceptional value discoverable only by reading every row in sequence; search time ∝ N ", .source "*(source: Designing Interfaces p.436-437, Fig. 9-1–9-4)*", .text "."],
      .rung true 3 "3" [.text " — a preattentive cue is used but weakly (e.g. a barely-larger font, ", .num .rung "<1.3×", .text " size ratio) so search stays closer to linear than constant ", .source "*(Designing Interfaces p.437, Fig. 9-3/9-4)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every exceptional/threshold-breaching value is encoded on ", .val .dataExceptionalEncodingChannelsMin 0 [.sep "≥", .num 0], .text " of the ", .val .dataPreattentiveVariables 0 [.num 0], .text " preattentive variables (hue, brightness, saturation, size, position/alignment, orientation, shape, texture) strongly enough that search is effectively O(", .val .dataSearchOrder 0 [.num 0], .text ") ", .source "*(Designing Interfaces p.436-438, Fig. 9-5)*", .text "."],
      .rung true 6 "6" [.text " — as ", .num .marker "5", .text ", and no exceptional value is styled identically to routine values (no coverage gaps) ", .source "*(Designing Interfaces p.436)*", .text "."],
      .rung true 7 "7" [.text " — the encoding is consistent/systemized across the whole table or dashboard — every outlier class gets its own reliable cue ", .source "*(Designing Interfaces p.438)*", .text "."],
      .rung true 8 "8" [.text " — as ", .num .marker "7", .text ", and the pop encoding stays selective (routine values remain quiet, roughly ", .num .rung "≤10%", .text " of visible values carry it) so the exceptional ones keep winning ", .source "*(Designing Interfaces p.436-438, [derived] selectivity corollary)*", .text "."],
      .rung true 9 "9" [.text " — multiple reinforcing preattentive channels used at once for critical values (e.g. size + color; on an app screen the colour of its state with its word or icon `[derived]`) ", .source "*(Designing Interfaces p.437, Fig. 9-4 pattern)*", .text "."],
      .rung true 10 "10" [.text " — the reinforced encoding is verified to \"pop\" at any table length, in a ", .num .rung "3", .text "-second glance, regardless of row count ", .source "*(Designing Interfaces p.436-438)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces marks it high for data-dense/dashboard surfaces."] } ]
  gap := [""]
}

def DATA_2 : Rule := {
  id := .DATA_2
  title := "One headline number; supporters subordinate and grouped"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A data-dense region needs one dominant \"most important number\" (size/weight/position) with supporting figures visually subordinate and grouped next to their meaning. The headline figure is no template `[derived]`: a huge number over a small label with a row of small stats and an accent, repeated per tile by habit, is a mark of a default look (", .ref .CRAFT_11, .text "); the figure earns its place with its history (", .ref .DATA_3, .text ") or its derivation (", .ref .DATA_7, .text ") beside it, at a size the type scale of the screen holds (", .ref .TYPE_1, .text "). One figure leads per view, in ink `[derived]`; the figures of tiles keep the tile ratio and stay in ink; a figure takes a colour only as a state that asks for an act (", .ref .COLOR_3, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug: importance sets prominence, and logical relations are shown as visual relations plus visual nesting (pp.55–56); the extract's #29 applies this doctrine directly to numeric content — if the reader must read every number to find the story, the region fails the same don't-make-me-think test as prose, because every unresolved \"wait, which number matters?\" moment fills the thought balloon Krug's First Law forbids (p.29). Refactoring UI, p.48; in dense scan-heavy contexts (dashboards/specs) the LABEL may lead because the user hunts for it (p.51), elsewhere the datum stars while its label shrinks — the heart-rate card keeps \"HEART RATE\" small and light while \"82 BPM\" is large and bold (pp.48–52). Mechanism: hierarchy pre-processes the region so the eye lands on the story instead of reconstructing it."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Identify the region's most task-important figure by task relevance: it must render at strictly greater size/weight/contrast than every other number in the region, and every supporting number sits under a heading or proximity cluster tying it to its meaning. If a reader must read every number to find \"the story,\" fail. Additionally: ", .val .dataLabelValueRunMax 0 [.sep "≥", .num 0], .text " fields in the literal `Label: Value` pattern at equal weight = fail unless it is a spec table scanned BY label. `[derived]` A tile that holds only a big number, a small label and decoration, with neither a comparator nor a derivation, is the big-figure template: flag; three or more such tiles in a row = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Revenue, Cost, Tax, Refunds, Net Profit — all 16px grey in one flat unlabeled row; the reader computes the hierarchy in their head. A row of four tiles, each a 48px number over a 10px label with an accent bar, and nothing that explains a number."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Net Profit $42,300\" at 28px semibold; the four contributors smaller, grouped beneath with a visible how-we-got-here path; the figure sits in its tile beside its six-month history."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-01, RU-14."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — all figures render at identical size/weight/contrast in a flat, unlabeled row; no headline figure exists ", .source "*(source: Don't Make Me Think p.29,55-56, \"flat Revenue/Cost/Tax/Refunds/Net-Profit row\"; Refactoring UI p.48, \"every piece of data given equal emphasis\")*", .text "."],
      .rung true 2 "2" [.text " — one figure is marginally larger but the difference is subtle enough to require a close look; grouping is absent ", .source "*(Don't Make Me Think p.29)*", .text "."],
      .rung true 4 "4" [.text " — ", .val .dataLabelValueRunMax 0 [.sep "≥", .num 0], .text " fields still run in literal equal-weight `Label: Value` form with no fix applied, even if a headline figure elsewhere is emerging ", .source "*(Refactoring UI p.48-52, \"Labels are a last resort\")*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " a headline figure clearly renders larger/bolder than every other number in the region on ", .val .dataHeadlineChannelsMin 0 [.sep "≥", .num 0], .text " of {size, weight, contrast}, AND no run of ", .val .dataLabelValueRunMax 0 [.sep "≥", .num 0], .text " fields sits in literal equal-weight `Label: Value` form (or the surface is a spec table scanned BY label — the sanctioned exception) ", .source "*(Don't Make Me Think p.29; Refactoring UI p.48-52)*", .text "."],
      .rung true 6 "6" [.text " — the headline figure wins on ", .num .rung "≥2", .text " of {size, weight, contrast} simultaneously, not just one ", .source "*(Refactoring UI p.48-52, heart-rate card: \"HEART RATE\" small/light, \"82 BPM\" large/bold)*", .text "; no tile is the bare big-figure template (a number, a label, decoration, and nothing that explains the number) ", .source "*([derived])*", .text "."],
      .rung true 7 "7" [.text " — most supporting figures are grouped/labeled to show their relationship to the headline; one relationship remains unclear ", .source "*(Don't Make Me Think p.29,55-56, \"Things that are related logically are related visually\")*", .text "."],
      .rung true 8 "8" [.text " — every supporting number sits under a heading or inside a proximity cluster tying it to its meaning — zero floaters ", .source "*(Don't Make Me Think p.55-56; Refactoring UI p.51, label-leads-in-scan-context exception correctly applied)*", .text "."],
      .rung true 9 "9" [.text " — under a blur/", .num .rung "3", .text "-second glance the eye lands on the headline figure first, with zero re-scanning needed ", .source "*(Don't Make Me Think p.29, \"First Law\")*", .text "."],
      .rung true 10 "10" [.text " — one figure unambiguously reads as \"the story\" via strictly greater size/weight/contrast, and every other figure is grouped/labeled to show how it contributes — matches the ✓ \"Net Profit: $", .num .example "42,300", .text "\" case ", .source "*(Don't Make Me Think p.29,55-56; Refactoring UI p.48-52)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Krug's expert marks it high (frequent dashboard failure mode); Refactoring UI's hierarchy entry high; RU's label entry medium (minority)."] } ]
  gap := [""]
}

def DATA_3 : Rule := {
  id := .DATA_3
  title := "Enforce comparisons; numbers without context are inert"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Show related values, baselines, trends, before/after side by side; never force the user to remember and mentally reconstruct the comparison. A headline figure that moves over time shows its recent history beside it, and the point where a change began is marked on that history `[derived]`. A comparison is fair, single and marked `[derived]`: it covers the same elapsed time, shows one baseline in two words or fewer, and never colours an unfinished period as a loss."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " About Face (Tufte's \"enforce visual comparisons\" grand principle applied), p.426. The cited case: a multi-stock chart lets a viewer see that two bank stocks move together and only loosely follow the index (Fig. 17-6 caption, p.426) — a judgment impossible from three separate single-line charts read in sequence. Mechanism: working memory cannot hold one chart while decoding another; co-presence is what makes correlation and good/bad judgments possible at all."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Any standalone metric with zero comparator (prior period, target, peer, or trend) in the SAME view = flag. For related series, verify they render on one shared canvas/axis rather than in separate sequential views the user must page between. `[derived]` A headline figure that changes over time carries its recent history in view (a sparkline or a short series); where a change began, the onset is marked on it. `[derived]` Fair comparisons: at ", .num .example "15:00", .text " \"today\" is compared with yesterday from ", .num .example "00:00 to 15:00", .text ", and the window shows in the tooltip; an unfinished period is neutral and its tail dashed; the earlier period is a grey or dashed line with no fill, behind the current one; each headline figure carries one comparison, a symbol and ", .val .dataHeadlineComparisonWords 0 [.num 0], .text " words at most; chart annotations come from event data, ", .val .dataAnnotationsMax 0 [.num 0], .text " at most, ", .val .dataAnnotationWords 0 [.num 0, .sep " to ", .num 1], .text " words each; a sparkline is ", .val .dataSparklineHeight 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " tall, with no axes and a dot on its last point, and covers the same days as the chart beside it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Revenue: $482K\" alone — good or bad? The user opens another report to know. Today at 10:00 shown in red against all of yesterday."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"$482K ▲12% vs last month\" with a 6-month sparkline inline; the sparkline marks the week the rise began. Today grey and dashed, compared with yesterday up to 10:00."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-08 (Fig. 17-6, Google Finance multi-stock comparison, p.426)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — a metric/value stands alone with zero comparator (no baseline, trend, prior period, peer) rendered in-view ", .source "*(source: About Face p.426, \"Revenue: $482K,\" nothing else)*", .text "."],
      .rung true 3 "3" [.text " — a comparator exists but requires navigation/memory (a link to \"view history\" rather than inline) ", .source "*(About Face p.426)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every displayed metric carries ", .val .dataComparatorsMin 0 [.sep "≥", .num 0], .text " comparator (baseline, trend, prior period, or peer) rendered in the SAME view, without navigation ", .source "*(About Face p.426)*", .text "."],
      .rung true 6 "6" [.text " — the comparator is directly relevant — matched time window/like-for-like peer or unit, not just any number nearby ", .source "*(About Face p.426)*", .text ".; an unfinished period is compared over the same elapsed time and never coloured as a loss ", .source "*([derived])*"],
      .rung true 7 "7" [.text " — related series that could be compared render on one shared canvas/axis rather than in separate sequential views the user must page between ", .source "*(About Face p.426, Fig. 17-6)*", .text "."],
      .rung true 8 "8" [.text " — as ", .num .marker "7", .text ", and the comparator is present for every metric in the region, not just the headline one ", .source "*(About Face p.426, [derived] extending the single-metric threshold to full coverage)*", .text ".; each headline figure carries one comparison: a symbol and a baseline of two words at most ", .source "*([derived])*"],
      .rung true 9 "9" [.text " — multiple related series/variables render together such that a relationship becomes visible that wouldn't be from separate views ", .source "*(About Face p.426, Fig. 17-6, Barclays/UBS/S&P correlation)*", .text "; the history of a moving headline figure marks the onset of its change ", .source "*([derived])*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ tile exactly: an in-view trend delta (e.g. ▲", .num .example "12%", .text " vs last month) plus an inline sparkline, or the Google Finance multi-stock comparison standard ", .source "*(About Face p.426)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — About Face marks it high for any data/dashboard surface."] } ]
  gap := [""]
}

def DATA_4 : Rule := {
  id := .DATA_4
  title := "Integrate; never dequantify; keep data honest"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " (a) Label in place — no separate legend round-trips; labels beat legends, legends beat axis-interpolation: pick the least indirection the density allows. (b) A gauge/bar/color supplements the numeral, never replaces it. (c) Show only data with quality/relevance/integrity — stale values never wear live-data authority; a money screen says once what its money includes, and a live screen says when its data was fetched and how often it refreshes `[derived]`. (d) `[derived]` A chart, a sparkline or a ring is drawn from a real figure and says it; a picture of data with no data behind it (a sparkline that follows no series, a ring at an invented share, a soft rounded block standing in for content) is decoration in the shape of data. Where a legend is needed, it sits inside its chart's own block. (e) `[derived]` Every chart and every encoded visual says in words, on it or beside it, what one mark is and what it measures. Every length, area and count of marks is proportional to its value."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " About Face, p.427. On dequantifying, p.428. On honesty, p.427. Designing Interfaces on the indirection ladder, p.445. Mechanism: each hop (mark → legend → meaning) is excise; a visual-only quantity forces estimation; stale data in live clothing spends trust."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Chart meaning fully decodable from on-mark/adjacent labels; more than ", .val .dataLegendRoundTripsMax 0 [.num 0], .text " legend round-trip to identify one series = fail; ", .val .dataDirectLabelSeriesMax 0 [.sep "≤", .num 0, .sep "–", .num 1], .text " series → direct end-labels required; denser charts may use a legend but every entry must be unambiguously traceable to its mark (unique hue/shape pairing, no near-duplicate colors). (b) Any value rendered only as bar/ring/color with no adjacent numeral = fail. (c) Each displayed field maps to a consuming workflow/decision (zero-consumer fields flagged); possibly-stale values carry an \"as of\" marker; any value older than its own stated recency claim fails. `[derived]` A money screen states its basis once (\"net of tax, before fees, in EUR\"), and an estimated figure wears a chip that gives its method on demand; a freshness label exists, and the refresh interval it states matches the code; a live count names its window (\"last ", .num .example "30", .text " minutes\"). (d) `[derived]` Each sparkline, ring and bar maps to a named figure of the product's data, readable as a numeral beside it or on demand (", .ref .DATA_6, .text "); a data-shaped mark with no figure behind it = fail; a legend placed outside its chart's block = flag. A measure against a target is drawn as a bullet graph (", .ref .DATA_15, .text "). (e) `[derived]` Each chart and each encoded visual (a row of coloured dots, a grid of check marks, a band of thin bars) carries words on it or beside it: what one mark is and what it measures (\"one dot per day; filled: paid on time\"). A reader states both within ", .val .dataMarkMeaningSeconds 0 [.num 0, .sep " seconds"], .text ", with no legend hunt; a visual whose mark is not named in words = fail. Each length, area and count of marks is proportional to its value: a bar part at a third of its bar shows a third of the total, and ten dots stand for ten. A part whose size follows no value, or a bar laid on for decoration, = fail; where the page names its values, measure each mark against its value. Axes follow ", .ref .DATA_11, .text ". The main picture of a screen prints its one answer at the point it belongs to: the open sum over the bar of this week, the share that has landed beside its place on the map. Counted blind `[derived]`: ", .num .source "4", .text " of ", .num .source "5", .text " dashboards picked by one demanding person, against ", .num .source "10", .text " of ", .num .source "40", .text " others."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 4-line chart identified only via a corner legend; a storage ring with no numbers; a cached \"last login\" rendered identically to real-time fields; a tile whose wavy sparkline follows no series. Revenue with no basis, and a \"Live\" dot on data cached for an hour. A row of coloured dots under a client's name, with no word on what a dot is. A stacked bar whose three parts are equal while their figures are ", .num .example "10, 30 and 60", .text "."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Lines end-labeled in place; \"184 GB of 256 GB (72%)\" at the ring's center; Last login: 3:14 PM (as of last night's sync) on the cached field; the tile's sparkline is the last 6 months of the figure beside it. \"Net of VAT · Updated 2 min ago\", then \"refreshes every 5 min\". The dots captioned \"Last ", .num .example "12", .text " invoices, filled: paid on time\"; the stacked bar parts drawn at ", .num .example "10, 30 and 60", .text " percent of its length."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-08, UP-02."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — a chart with ", .num .rung "≥3", .text " series decodable ONLY via a distant legend requiring repeated eye travel, OR any bar/gauge/ring/color-intensity value shown with zero accompanying numeral, OR stale data rendered with the same visual authority as live data and no \"as of\" marker ", .source "*(source: About Face p.427 legend-as-excise; About Face p.428 dequantify; About Face p.427 integrity; Designing Interfaces p.445 labels-vs-legends)*", .text "."],
      .rung true 3 "3" [.text " — a legend exists but is partially redundant (some series color-coded near their data, others not), OR a gauge's numeral exists but is buried behind hover/a secondary screen, OR only ", .num .rung "1-2", .text " fields show the no-consumer/staleness problem ", .source "*(About Face p.427-428)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " chart meaning is decodable from what's rendered on/adjacent to each element with at most one required legend glance (", .val .dataDirectLabelSeriesMax 0 [.sep "≤", .num 0, .sep "–", .num 1], .text " series directly end-labeled, or a denser chart's legend entries are unambiguously traceable via unique hue/shape pairing); every gauge/bar/ring value has an adjacent numeral; every displayed field has an identified consumer and any possibly-stale value carries an \"as of\" indicator ", .source "*(About Face p.427-428; Designing Interfaces p.445)*", .text "."],
      .rung true 6 "6" [.text " — as ", .num .marker "5", .text ", and the numeral is prominent and co-located (legible at the same glance as the visual, not just \"somewhere nearby\") ", .source "*(About Face p.428)*", .text "; every sparkline, ring and bar is drawn from a real figure ", .source "*([derived])*", .text "."],
      .rung true 7 "7" [.text " — every series/element is directly labeled at or beside its data, zero separate legend box needed; stale values are visually de-emphasized relative to live ones (not just labeled) ", .source "*(About Face p.427-428)*", .text ".; a money screen states its basis once, and its freshness label matches the real refresh ", .source "*([derived])*"],
      .rung true 8 "8" [.text " — as ", .num .marker "7", .text ", plus zero near-duplicate legend colors/shapes anywhere a legend is still used, and every field maps to a documented persona/workflow decision ", .source "*(About Face p.427; Designing Interfaces p.445)*", .text "."],
      .rung true 9 "9" [.text " — the number is integrated INTO the visual itself (e.g. printed at a ring's center), and all shown fields map to an actual decision/action a documented persona takes ", .source "*(About Face p.428, \"184 GB of 256 GB used (72%)\")*", .text "."],
      .rung true 10 "10" [.text " — full integration of text, graphics, data, input, and output in one display — no decode step exists anywhere, matching the ✓ integrated tally/gauge/freshness case in full ", .source "*(About Face p.427-428, Fig. 17-7)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — experts split 2–2 (About Face's integrate + don't-dequantify entries high; About Face's quality/integrity entry and Designing Interfaces' labels/legends entry medium); high chosen because the two high lines govern sub-rules (a) and (b), which carry 6 of the 10 points."] } ]
  gap := [""]
}

def DATA_5 : Rule := {
  id := .DATA_5
  title := "Order is a legibility decision"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A default sort can hide the story (alphabetical) or surface it (magnitude/severity/recency); choose deliberately and offer resort where the data holds multiple stories."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces' Texas cancer-data pair: sorted alphabetically, the data prompts no interesting questions (p.441); resorted numerically, the graph raises real questions, such as why one city ranks first (pp.441–442). Mechanism, p.442 — order determines which comparisons are physically adjacent, so the default sort silently chooses which questions the display can raise."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Table/chart ", .val .dataSortTableMinRows 0 [.sep "≥", .num 0], .text " rows with a primary quantitative metric: a sort control exists on at least that metric's column; arbitrary/alphabetical default order (where the data isn't alphabetically meaningful and a magnitude order would surface the finding) with no resort control = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " City metrics locked alphabetical with no sort control — extremes and outliers scattered invisibly through the list."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Click-to-sort numeric ordering putting the outliers adjacent at top/bottom, surfacing the Galveston-class question instantly."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-04 (Fig. 9-7 alphabetical vs. Fig. 9-8 numeric, pp.441–442)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — a ", .val .dataSortTableMinRows 0 [.sep "≥", .num 0], .text "-row quantitative table has a fixed, non-meaningful default order (e.g. alphabetical) and no sort control at all ", .source "*(source: Designing Interfaces p.441, city-metrics-table ✗)*", .text "."],
      .rung true 3 "3" [.text " — a sort control exists but only for a non-primary column, or is hidden/hard to discover ", .source "*(Designing Interfaces p.441)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " a sort control exists for at least the numeric column of primary interest ", .source "*(Designing Interfaces p.441-442)*", .text "."],
      .rung true 6 "6" [.text " — the default order itself is chosen deliberately — magnitude/severity/recency to surface the finding, or alphabetical only where lookup-by-name IS the task ", .source "*(Designing Interfaces p.441, \"doesn't lead you to ask interesting questions\")*", .text "."],
      .rung true 7 "7" [.text " — sorting the primary metric puts the extremes/outliers adjacent at top/bottom within the first screenful (not split across pagination/grouping) ", .source "*(Designing Interfaces p.441-442, Fig. 9-8, Galveston example)*", .text "."],
      .rung true 8 "8" [.text " — multiple columns are sortable, with clear visual feedback on current sort direction/column ", .source "*(Designing Interfaces p.442)*", .text "."],
      .rung true 9 "9" [.text " — sorting surfaces genuine outliers/relationships immediately, and where the data holds multiple stories ", .num .rung "≥2", .text " columns are combinably sortable ", .source "*(Designing Interfaces p.442, \"lets users make different kinds of comparisons\")*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ click-to-sort case exactly: numeric ordering puts outliers adjacent at top/bottom, surfacing the Galveston-class question instantly, across every re-sortable dimension the data holds ", .source "*(Designing Interfaces p.441-442, Fig. 9-7/9-8)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Designing Interfaces: high specifically for exploratory data tables, low for short fixed lists → med overall."] } ]
  gap := [""]
}

def DATA_6 : Rule := {
  id := .DATA_6
  title := "Detail on demand keeps the overview clean; filters live and in context"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Exact values/slices go behind hover/tap/selection (datatip, spotlight); permanently labeling everything is noise, NO route to precision equally fails. Search/filter over data is interactive, iterative, contextual, and combinable."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces: Datatips/Data Spotlight patterns (Ch.9) — spotlight dims all but the pointed-at slice. The four filter-quality criteria, pp.444–445. The ski-trail map case, p.444 — filters toggled live, in place. Mechanism: precision-on-demand resolves the label-clutter vs. no-precision dilemma; in-context filtering preserves the user's mental frame across refinements."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Data-dense view: (a) a hover/tap/selection route to exact values exists; (b) permanent all-values labeling = noise flag; (c) filter UI scores ", .val .dataFilterCriteriaMet 0 [.num 0, .sep "/", .num 1], .text " on the criteria — results update without degrading keystroke responsiveness, a result set can be progressively narrowed without restarting, matches shown in context of surrounding data (not a blank results page), and at least one AND/OR/negation combination of ", .val .dataFilterCombinedConditionsMin 0 [.sep "≥", .num 0], .text " conditions is supported. One-condition-at-a-time, context-discarding reloads, or keystroke-lagging filters are gaps."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A map labeling every point permanently; a search allowing price OR bedrooms but never both, each search reloading to a blank page, every keystroke stuttering the input."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Clean overview + datatips on hover; multiple filter toggles narrowing the same view in place, instantly."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-11 (Fig. 9-10 ski-trail map, p.444)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — fails ", .num .rung "≥3", .text " of the ", .num .rung "4", .text " filter-quality items (interactive/iterative/contextual/complex) — single-condition-only filters, full page reload per search, stuttering keystrokes; AND/OR every point permanently labeled with no precision-on-demand route ", .source "*(source: Designing Interfaces p.444-445, property-search ✗)*", .text "."],
      .rung true 3 "3" [.text " — meets ", .num .rung "1–2", .text " of the ", .num .rung "4", .text " filter items (e.g. fast but not combinable, or combinable but not contextual); a precision route exists for some marks only ", .source "*(Designing Interfaces p.444)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " meets ", .val .dataFilterCriteriaThreshold 0 [.num 0], .text " of the ", .val .dataFilterCriteriaCount 0 [.num 0], .text " filter-quality items; a hover/tap/selection route (datatip/spotlight) reveals exact values on every dense mark ", .source "*(Designing Interfaces p.444-445)*", .text "."],
      .rung true 6 "6" [.text " — no permanent all-values labeling remains — labels appear on demand or only on key values, leaving the overview clean ", .source "*(Designing Interfaces Ch.9, datatip/spotlight pattern)*", .text "."],
      .rung true 7 "7" [.text " — all ", .val .dataFilterCriteriaMet 1 [.num 0], .text " filter-quality items are met (interactive, iterative, contextual, complex) ", .source "*(Designing Interfaces p.444-445)*", .text "."],
      .rung true 8 "8" [.text " — as ", .num .marker "7", .text ", and active filters are displayed and individually removable, not only clearable wholesale ", .source "*(Designing Interfaces p.444-445, [derived] filter-state legibility corollary)*", .text "."],
      .rung true 9 "9" [.text " — all ", .val .dataFilterCriteriaMet 1 [.num 0], .text " items met AND demonstrated live/instantly with zero perceptible lag even under combined multi-condition filters ", .source "*(Designing Interfaces p.444, ski-trail map, Fig. 9-10)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ case exactly: a clean overview with datatips on hover, plus multiple filter toggles narrowing the same view in place, instantly, with legible removable filter state ", .source "*(Designing Interfaces p.444, Fig. 9-10)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces marks the filter criteria high for any search/filter-bearing product."] } ]
  gap := [""]
}

def DATA_7 : Rule := {
  id := .DATA_7
  title := "Derived money must show its arithmetic [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " When one figure is computed from others (net payable from estimate − exclusions − deductible against coverage), the display makes the derivation traceable: a visible tally structure (operands → operations → result), grouped as one unit, ordered as the computation runs, the result as the headline. Peer-chip scatter forces the user to do the accounting in their head — displaced complexity."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived, four-book convergence. About Face, p.426, legends-as-excise (p.427), and the numbers themselves must stay on display (p.428) — related money values must sit together, labeled in place, fully quantified. Laws of UX (Tesler), p.108, quoted from Saffer 2006; statement p.107, Gmail absorption example p.110 — arithmetic the system already performed must not be re-performed by the reader. Krug: every unresolved \"how do these tally?\" moment is the think-tax his First Law forbids (p.29), and data legibility is hierarchy + grouping: \"Things that are related logically are related visually\" (pp.55–56). Designing Interfaces, p.218 and sorting puts different points side by side and allows new comparisons (pp.441–442) — grouping and ordering ARE meaning. Convergence: no single book states the money-tally form, but comparison-enforcement + complexity-absorption + hierarchy/grouping + order-as-meaning jointly entail it."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Every displayed derived figure: its operands and operations are visible in one grouped unit, ordered as the computation runs, result terminal and dominant (headline weight per ", .ref .DATA_2, .text "). (b) Sum-reconciliation check: the visible components arithmetically reconcile to the stated total (compute it), or the discrepancy is explained inline — a total whose visible parts don't sum to it with no inline explanation = fail. (c) The related money values share one region (", .ref .LAY_10, .text "), never scattered as equal-weight chips across the view."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 1,580 / 2,500 / 2,000 / 500 as four disconnected equal-weight chips in different corners — the user reverse-engineers the arithmetic and can't tell if the numbers even reconcile."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A tally block: estimate 2,500 → covered cap 2,000 → − deductible 500 → **net payable 1,580**, each line labeled, the mismatch (500 excluded) stated inline; components sum to the headline."] },
    { kind := .crop, label := "Crop.",
      head := [.text " AF-08 (comparison/integration anchor), DI-01 (headline pop)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      head := [.text " ([derived] — four-book convergence; no single book states the money-tally form directly)"],
      lines := [
      .rung true 0 "0" [.text " — the derived figure's operands/values render as disconnected equal-weight chips scattered across the view, with no visible tally structure — the reader must reverse-engineer the arithmetic ", .source "*(source: [derived] from Krug p.29,55-56 flat-hierarchy failure; About Face p.426-428 comparison/integration; Designing Interfaces p.218,441-442 grouping/ordering-as-meaning)*", .text "."],
      .rung true 2 "2" [.text " — some operands are shown but ", .num .rung "≥1", .text " is left implicit, AND/OR the visible components don't reconcile to the stated total with no inline explanation ", .source "*(Laws of UX — Tesler p.107-110, unabsorbed complexity pushed onto the reader)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every operand and operation of the derived figure is visible in one grouped tally structure, all related money values share one region, and the visible components arithmetically reconcile to the stated total (or a discrepancy is explained inline) ", .source "*(Designing Interfaces p.218 \"grouped items look related\"; About Face p.428)*", .text "."],
      .rung true 6 "6" [.text " — the tally lines run in the order the computation runs (inputs → adjustments → result terminal), not shuffled ", .source "*(Designing Interfaces p.441-442, \"order determines which comparisons are physically adjacent\")*", .text "."],
      .rung true 7 "7" [.text " — the result is the terminal line rendered at strictly greater weight than its operands (headline weight per ", .ref .DATA_2, .text "), not a visual peer ", .source "*(Krug p.55-56)*", .text "."],
      .rung true 8 "8" [.text " — all related money values sit in exactly one grouped region with zero related figures sitting elsewhere on the view ", .source "*(Designing Interfaces p.218)*", .text "."],
      .rung true 9 "9" [.text " — the arithmetic is fully absorbed by the system and shown, not re-performed by the reader — the tally reads as pre-computed, per Tesler's complexity-conservation standard ", .source "*(Laws of UX — Tesler p.107-110)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ tally block exactly: estimate → covered cap → deductible → net payable, each line labeled, mismatch stated inline, components sum to the headline, headline dominant ", .source "*(About Face p.426,428; Krug p.29,55-56; Designing Interfaces p.218,441-442; Laws of UX — Tesler p.107-110)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — the convergent sources score high (Laws of UX marks Tesler high; Krug marks the numbers-hierarchy doctrine high); derived money on data surfaces is the doc's title failure mode."] } ]
  gap := [""]
}

def DATA_8 : Rule := {
  id := .DATA_8
  title := "Numeric formatting is a system"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Right-align numeric columns (decimals stack); consistent precision, units, currency notation everywhere; related data may share one hierarchical cell to cut column count. A rendered number never shows an artefact of its computation, its formatting or its locale, and a number in a column or one that changes in place is set in tabular figures with room for its next digit `[derived]`. The decimals of a money figure follow the Figure decimals setting of the design record: at the size and ink of the figure by default, muted only when the record picks it."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.130. On columns, p.244. Mechanism: a fixed decimal position turns magnitude comparison into a purely visual length/alignment read; merged hierarchical cells (name+role, amount+type) cut column count without losing data."] },
    { kind := .test, label := "Objective test.",
      head := [.text " `text-align: right` on all currency/quantity/percent columns (decimal points align vertically row to row); one precision and one unit/currency notation per column (mixed ", .num .example "2dp/0dp", .text " in one column = fail); any table where some columns hold naturally related atomic fields (amount+type, name+role) is a restructuring candidate — pair them into one hierarchical cell. `[derived]` Artefacts: feed ", .num .example "0", .text ", ", .num .example "1", .text ", null, negative zero, ", .num .example "119.6", .text " seconds and raw markup, then search the screen for NaN, Infinity, undefined, null, \"", .num .example "-0", .text "\", \"", .num .example "1m 60s", .text "\", \"", .num .example "1", .text " visitors\", a stray zero or a tag shown raw: each = fail. Plurals and number formats come from the locale. A compact figure rounds toward zero (", .num .example "999,999", .text " reads ", .num .example "999.9K", .text ", exact on hover). No data shows a dash, never a zero amount or a zero percent. A real tiny share reads \"", .val .dataTinyShare 0 [.sep "<", .num 0, .sep ".", .num 1, .sep "%"], .text "\". A change caps past ", .val .dataDeltaCap 0 [.num 0, .sep "%"], .text ", a new item reads \"new\", and a ratio changes in its own unit. A change on a base under ", .val .dataSmallBase 0 [.num 0], .text " shows \"was N\" in grey. A list of shares states its base. Relative time reads \"just now\" under a minute and an absolute date after ", .val .dataRelativeTimeDays 0 [.num 0], .text " days. A derived time state (open now) uses the place's time zone. Tabular figures: the computed `font-variant-numeric` of every column number and every number that changes in place includes `tabular-nums`; tick ", .num .example "9 to 10", .text " and ", .num .example "99 to 100", .text ": no neighbour moves. Figure decimals: every money figure follows the value the record picks; muted decimals sit at ", .val .dataMutedDecimals 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text " of the figure size, in the muted grey."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A left-aligned price column with mixed 2dp/0dp precision — decimals fall at inconsistent positions, comparison requires reading every value. \"−100%\" in red for a change from 1 to 0; \"1 members\"; \"$1M\" for 999,999; a timer whose label jitters every second."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Right-aligned, uniform precision, decimals stacked; \"amount + type\" merged as one two-line hierarchical cell. \"was 1\" in grey; \"1 member\"; \"$999.9K\"; a timer in tabular figures whose label holds still."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-21, RU-11."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — a numeric table column is left- or center-aligned (decimals don't line up), with mixed precision in ", .num .rung "≥2", .text " columns ", .source "*(source: Refactoring UI p.130)*", .text "."],
      .rung true 3 "3" [.text " — some numeric columns are right-aligned but ", .num .rung "≥1", .text " remains left/center-aligned, or exactly one column mixes precisions (e.g. ", .num .example "2dp and 0dp", .text ") ", .source "*(Refactoring UI p.130)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every currency/quantity/percent column is right-aligned with decimals stacking vertically row to row, and one precision holds per column everywhere ", .source "*(Refactoring UI p.130)*", .text "."],
      .rung true 6 "6" [.text " — one unit/currency notation holds per column (symbol placement, thousands separators consistent) — no mixed notation within a column ", .source "*(Refactoring UI p.130, [derived] notation-consistency corollary)*", .text ".; no number shows an artefact of its computation, its formatting or its locale, and numbers that change in place hold still in tabular figures ", .source "*([derived])*"],
      .rung true 7 "7" [.text " — candidate hierarchical-cell pairs (naturally related atomic fields, e.g. amount+type, name+role) are identified and some are merged where the column needn't be sortable ", .source "*(Refactoring UI p.244)*", .text "."],
      .rung true 8 "8" [.text " — all obvious hierarchical-cell pairs are merged, cutting column count without losing data ", .source "*(Refactoring UI p.244)*", .text "."],
      .rung true 9 "9" [.text " — right-alignment, precision, and notation consistency hold across every table in the product, not just the one audited ", .source "*(Refactoring UI p.130,244, [derived] product-wide extension)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ case exactly: right-aligned, uniform precision, decimals stacked, plus \"amount + type\" merged as one two-line hierarchical cell ", .source "*(Refactoring UI p.130,244)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — both Refactoring UI source entries (alignment; grid/column restructuring) are marked medium."] } ]
  gap := [""]
}

def DATA_9 : Rule := {
  id := .DATA_9
  title := "Redundant coding for critical distinctions"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Status/severity/category that matters gets ", .val .dataRedundantChannelsMin 0 [.sep "≥", .num 0], .text " channels (color + icon + text); a hue-only distinction is fragile and less legible for everyone."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces, p.438, Fig. 9-6 — the grouping survives grayscale, print, and colorblindness. Universal Principles, p.204. Mechanism: two independent channels mean loss of any one (colorblindness, grayscale, screenshot, glare) leaves the distinction intact. Full mechanics → ", .ref .COLOR_7, .text "."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Grayscale-simulate every status/severity pair: still distinguishable, or fail. For any chart distinguishing ", .val .dataCategoricalSeriesMin 0 [.sep "≥", .num 0], .text " categorical series, count independent encoding channels per series — color alone = ", .val .dataSingleChannelFails 0 [.num 0], .text " = fail for distinctions that matter; ", .val .dataRedundantChannelsMin 0 [.sep "≥", .num 0], .text " channels (hue + shape / hue + line-style / color + icon + label) = pass."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Red-vs-green severity dots only — identical in grayscale and to a colorblind reviewer."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Icon + text label per status, with colour on the statuses that ask for an act; grayscale-safe."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-10 (Fig. 9-6, pp.438–439)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — a critical value/state (or a ", .val .dataCategoricalSeriesMin 0 [.sep "≥", .num 0], .text "-categorical-series chart) relies on hue alone; grayscale/colorblind simulation collapses it into indistinguishable marks ", .source "*(source: Designing Interfaces p.438, single-channel scatter; Universal Principles p.204,233-238)*", .text "."],
      .rung true 3 "3" [.text " — a second channel exists but is inconsistently applied — some series/values get a distinct shape or icon, others share one ", .source "*(Designing Interfaces p.438; Universal Principles p.233-238)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every critical status/severity/category distinction is carried by ", .val .dataRedundantChannelsMin 0 [.sep "≥", .num 0], .text " independent channels (hue+shape, hue+line-style, or color+icon+text), and grouping/distinction survives a grayscale check ", .source "*(Designing Interfaces p.438, Fig. 9-6; Universal Principles p.233-238)*", .text "."],
      .rung true 6 "6" [.text " — every ", .val .dataCategoricalSeriesMin 0 [.sep "≥", .num 0], .text "-categorical-series chart specifically uses ", .val .dataRedundantChannelsMin 0 [.sep "≥", .num 0], .text " channels per series, not just isolated status values ", .source "*(Designing Interfaces p.438-439, Fig. 9-6)*", .text "."],
      .rung true 7 "7" [.text " — the redundant channel is chosen for maximal legibility — high-contrast shapes/icons/line-styles, not near-identical glyphs ", .source "*(Designing Interfaces p.438)*", .text "."],
      .rung true 8 "8" [.text " — threshold met with ", .val .dataRedundantChannelsMin 0 [.sep "≥", .num 0], .text " independent DIVERSE (not homogeneous) encodings for every critical value across the whole product, not just one screen ", .source "*(Universal Principles p.204,233-238)*", .text "."],
      .rung true 9 "9" [.text " — full multidimensional encoding as in the book's own reference case — position + hue + redundant shape all legible together, verified in both color and grayscale ", .source "*(Designing Interfaces p.438, Fig. 9-6)*", .text "."],
      .rung true 10 "10" [.text " — matches the book's own \"Super Cow\" diverse-redundancy standard — every genuinely critical path/value verified by simulating loss of each single channel, icon+text throughout, with colour where the state asks for an act ", .source "*(Universal Principles p.204,233-238)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces and Universal Principles both mark it high."] } ]
  gap := [""]
}

def DATA_10 : Rule := {
  id := .DATA_10
  title := "Small multiples: repeat one consistent chart, never rescale per panel"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " To show more dimensions than one plot holds, repeat a small identical chart across a labeled grid — identical size, axis scale, encoding; per-panel auto-scaling manufactures fake visual differences."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Designing Interfaces, p.466, quoting Tufte, p.466. Craft requirement, p.467; and users must see which data dimension varies across the panels (p.467). Mechanism: the grid IS the comparison — any per-panel variation in scale or encoding injects a visual difference that carries no data, corrupting every cross-panel read."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Every panel shares one y-axis range, identical size, and one encoding — any panel independently auto-scaled or differently colored than its siblings = defect; row/column headers state which dimension varies across which grid axis, or fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 12 panels each auto-scaled — two panels with wildly different absolute ranges rendered visually identical."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One fixed y-range and one styling across all 12, dimension labels on rows/columns; a taller bar is genuinely larger."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-12 (Fig. 9-26/9-27, pp.467–468)."] },
    { kind := .score, label := "Score (0–10 ladder).",
      lines := [
      .rung true 0 "0" [.text " — panels in a small-multiples grid use inconsistent axis scales/encodings, manufacturing fake visual differences ", .source "*(source: Designing Interfaces p.467, auto-scaled-12-panel ✗)*", .text "."],
      .rung true 3 "3" [.text " — axis scales are consistent but panel sizing/styling varies slightly — not a fully clean repeated unit ", .source "*(Designing Interfaces p.467)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " all panels share identical size, one shared axis scale, and one encoding ", .source "*(Designing Interfaces p.466-467)*", .text "."],
      .rung true 6 "6" [.text " — no visual difference across panels carries meaningless variation — decorative per-panel drift is eliminated ", .source "*(Designing Interfaces p.467, \"eliminate the visual differences that don't mean anything\")*", .text "."],
      .rung true 7 "7" [.text " — row/column headers state which data dimension varies across which grid axis ", .source "*(Designing Interfaces p.467)*", .text "."],
      .rung true 8 "8" [.text " — as ", .num .marker "7", .text ", and the labeling is unambiguous — no guessing which dimension varies on which axis ", .source "*(Designing Interfaces p.467)*", .text "."],
      .rung true 9 "9" [.text " — the grid demonstrably enforces comparison of changes/differences the way Tufte's small-multiples doctrine intends — the bigger story reads across panels at a glance ", .source "*(Designing Interfaces p.466, quoting Tufte)*", .text "."],
      .rung true 10 "10" [.text " — full Tufte-grade small multiples: consistent panels, clear axis labeling, AND an additional encoded dependent variable (e.g. color) layered on top without breaking comparability ", .source "*(Designing Interfaces p.466-468, Fig. 9-26/9-27)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Designing Interfaces marks it medium (applies only to multi-panel comparative dashboards)."] } ]
  gap := [""]
}

def DATA_11 : Rule := {
  id := .DATA_11
  title := "The chart type follows the data [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The chart type follows the question the data answers: a change over time is a line (standing bars when the series has many zero periods), a comparison between items is lying bars, a share of a whole is a pie or a donut with at most ", .val .dataPieMaxParts 0 [.num 0], .text " parts, and a share of ", .val .dataNearEqualSlices 0 [.num 0, .sep " or ", .num 1], .text " near-equal parts is one segmented bar. A quantity takes the most accurate encoding that fits, on an honest axis, at a step that follows its span `[derived]`. A chart that carries more series than a reader can follow is split (", .ref .DATA_10, .text "); a chart with no data yet says so and says what will fill it. The marks of data are neutral `[derived]`: bars, meters, ticks, counts and figures are ink and grey by default, or one data hue at three strengths when the design record picks the Data colour setting; one bar, one point or one meter takes a colour only when it is the fact that asks for an act: the accent, or the colour of its state when the exception is a state (over its limit, late, too weak); several hues stand only for categories that the reader must name (", .ref .COLOR_8, .text "). A meter or a progress bar is a thin strip: a faint track and a fill in ink, coloured only as that one mark; the Meter style setting of the design record may pick ticks, a lit fill or a hatch instead. A meter with a goal shows its value, its goal and the remainder, and takes the alert colour only past its warning line. A change takes its colour from what it means, not from its direction, and a graded scale grows toward the problem `[derived]`. Chart hover, its target and the legend as a control follow ", .ref .DATA_14, .text ". Where the data has a place, a body or a number of things that can be seen, the picture may take that form: a map, a plan of the room, a photo with its marks, one square for each thing `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived, three-quote convergence. About Face, quoted under ", .ref .DATA_3, .text ", p.426 — each chart type makes one comparison physical (a slope, a length, an angle), and the wrong type hides the comparison the data holds. Designing Interfaces, quoted under ", .ref .DATA_10, .text ", p.467 — a pie of nine thin slices and a chart of twelve crossing lines draw differences that no reader can rank. About Face, quoted under ", .ref .DATA_4, .text ", p.427 — an empty chart frame shows that a chart is possible, not a fact. Convergence: no single book states the rule as one; feedback from the person who picked the look named it, and the three jointly entail it."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Name the question each chart answers: change over time → a line, or standing bars when the series has many zero periods; comparison between items → bars; share of a whole → a pie or a donut with ", .val .dataPieMaxParts 0 [.sep "≤", .num 0], .text " parts (more parts → bars, or the small ones grouped as one named part). A type that hides its question (a pie for a trend, a line across categories that have no order) = fail. `[derived]` The encoding is the most accurate that fits: position, then length, then intensity, then area or angle; a lower rung where a higher one fits = fail. A pie or donut of ", .val .dataNearEqualSlices 0 [.num 0, .sep " or ", .num 1], .text " near-equal slices becomes one segmented bar; bars over time stand and bars across categories lie. (b) A chart whose series cannot be told apart at a glance (more than ", .val .dataSeriesSplitLimit 0 [.num 0, .sep "–", .num 1], .text " lines that cross) is split into small multiples (", .ref .DATA_10, .text "). (c) A chart with no data shows a plain statement and what will fill it, never an empty frame and never invented points. (d) `[derived]` Marks of data in a colour that asks for no act = fail: bars, meters, ticks, counts and figures are ink and grey (or, when the record picks the Data colour setting, one data hue at three strengths: pale for tracks and de-emphasis, medium for data, strong only for what needs an act, a pale bar allowed a solid cap of ", .val .dataBarCapHeight 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", a few strong marks per card at most, and the hue never standing for good or bad), and several hues stand only for named categories, each with its label; the one mark that asks for an act takes the accent, or the colour of its state when the exception is a state (a meter over its limit, a password too weak), never the accent in place of that state colour. A change takes its colour from its meaning: a rise in a figure where lower is better (cost, churn) takes the alert colour, and a neutral figure (volume, spend) stays grey both ways; gain and loss colours follow the reader's market and carry ▲ or ▼. In a graded scale the worst value is the most salient: blur the screen and the eye lands on it first. A magnitude uses one hue from pale to dark; a scale with a true midpoint uses two hues that meet there, with a key. (e) `[derived]` Grid lines sit at the strength of a divider, clearly under the ", .val .colorNonTextContrast 0 [.num 0, .sep ":", .num 1], .text " that the data marks hold. Axes are honest: bars start at zero, and a line starts higher only with its axis labelled; a bounded figure such as a rate runs on its full range (", .val .dataRateAxisRange 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text "); the y axis has ", .val .dataYTicks 0 [.num 0, .sep " to ", .num 1], .text " round ticks and the x axis ", .val .dataXTicks 0 [.num 0, .sep " to ", .num 1], .text "; lines are ", .val .dataLineWidth 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep "px"], .text " with point markers only on hover; a chart starts at the first day with data and offers \"show all\"; the step follows the span: hours for a day, days up to about ", .val .dataDayStepSpan 0 [.num 0], .text " days, months beyond; a chart title carries its figure. (f) `[derived]` A data mark is a flat fill: a gradient of two colours, a glow or any effect drawn over the data = fail; ", .ref .CRAFT_5, .text " names the one gradient that is allowed. A setting opens more only when the design record picks it: the Gradient fills setting a same-hue gradient on the one main meter, or one flat fill at ", .val .dataAreaFillAlpha 0 [.num 0, .sep " to ", .num 1, .sep "%"], .text " of its hue under an area chart; the Glow setting a glow in its own hue under the one main meter. (g) `[derived]` Meters: a meter with a goal shows value, goal and remainder on one tile, and with no goal set it draws no bar; render ", .num .example "79%", .text " and ", .num .example "81%", .text " against an ", .num .example "80%", .text " warning line, and only ", .num .example "81%", .text " takes the alert colour; a meter with a hard ceiling (a quota, storage) carries its action beside it; a deadline target shows a dashed projection, and a short pace takes the state colour; a ranked row shows its share as a ", .val .dataRankTrackHeight 0 [.num 0, .sep "px"], .text " track along its bottom edge. One meter style holds per product: a strip by default; ticks (", .val .dataMeterTicks 0 [.num 0, .sep " to ", .num 1], .text " thin ticks), a lit fill (with the Glow and Gradient fills settings) or a hatch for a movement beside a solid for a level, each only when the record picks it in the Meter style setting; a green to red ramp stays out (", .ref .COLOR_3, .text "). A picture in the form of its subject is understood with its words covered; one that needs a sentence to be read is replaced by the plain chart. Counted blind `[derived]`: ", .num .source "3", .text " of ", .num .source "5", .text " dashboards picked by one demanding person, against ", .num .source "5", .text " of ", .num .source "40", .text " others."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A donut of 9 slices for monthly revenue; an empty axis frame on a new account. One colour per bar in a chart of a single series; a red meter on every line of a list. Churn rising in green; a heatmap darkest on the best day; a bar chart starting at 2,103 with 11 ticks; a donut of three near-equal slices; a red storage bar at 50% with no action."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A line across the 12 months; on the new account, No sales yet. The first order draws this chart. Grey bars with the one late month in the alert colour; thin meters in ink, the single one over its limit in the alert colour. Churn rising in red with ▲; the worst cell darkest; bars from 0 with ticks 0, 1k, 2k; the three shares as one segmented bar; an ink bar to 80%, then amber with \"Clean up\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10 ladder).",
      head := [.text " ([derived] — no single book states the rule directly)"],
      lines := [
      .rung true 0 "0" [.text " — a chart type that hides its question (a pie for a trend, a line across categories with no order), OR a pie or donut with more than ", .val .dataPieMaxParts 0 [.num 0], .text " parts, OR an empty chart frame ", .source "*([derived])*", .text "."],
      .rung true 3 "3" [.text " — the type fits, but one chart carries more series than a reader can tell apart ", .source "*([derived])*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every chart's type fits its question (a line for change over time, bars for a comparison, a pie or donut for a share of ", .val .dataPieMaxParts 0 [.sep "≤", .num 0], .text " parts); no empty chart frame ", .source "*([derived])*", .text "."],
      .rung true 6 "6" [.text " — an overloaded chart is split into small multiples (", .ref .DATA_10, .text ") ", .source "*([derived])*", .text ".; each quantity sits on the most accurate encoding that fits, on an honest axis ", .source "*([derived])*"],
      .rung true 7 "7" [.text " — a chart with no data states it and says what will fill it ", .source "*([derived])*", .text "."],
      .rung true 8 "8" [.text " — the parts of a share beyond five are shown as bars or grouped as one named part ", .source "*([derived])*", .text ".; a share of near-equal parts is one segmented bar ", .source "*([derived])*"],
      .rung true 9 "9" [.text " — the question each chart answers is its title or its first label ", .source "*([derived])*", .text ".; each chart title carries its figure ", .source "*([derived])*"],
      .rung true 10 "10" [.text " — every chart on the surface passes every check of the test: the type, the count of parts and series, the empty state, the titled question, and the neutral marks, quiet grid lines and flat fills of checks (d) to (g), with the honest axes of check (e) and the meters of check (g) ", .source "*([derived])*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived principle with no direct expert weight line; seeded by ", .ref .DATA_3, .text " (high) and ", .ref .DATA_10, .text " (med)."] } ]
  gap := [""]
}

def DATA_12 : Rule := {
  id := .DATA_12
  title := "Content is real or shaped like the product [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A screen is designed and shown with the product's own content: its real name, realistic records with values and units, the item count of a real account, counts that add up, and ONE state worth seeing (an alert, a late item, an empty result). Sample data is shaped like the product's world. It is never filler (lorem text, three identical rows, \"Item ", .num .example "1", .text "\", \"Test user\", a stock sample name), and never a detail invented to look specific (a batch number, a percentage nobody measured): a field with no value stays empty. A figure, a record or a fact shown in two places reads the same in both and is claimed once; a claim of count, speed, popularity or praise carries its source, and sample data is marked where its reader needs it `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived, three-quote convergence. About Face, quoted under ", .ref .DATA_4, .text ", p.427 — an invented figure is poor-quality information by construction, and one found false makes the reader doubt the real ones. About Face, quoted under ", .ref .DATA_7, .text ", p.428 — counts that do not add up and rows that repeat show that no number stands behind the display. Designing Interfaces, quoted under ", .ref .DATA_5, .text ": \"doesn't lead you to ask interesting questions\" (p.441) — filler raises no question: a design judged on three identical rows was never tried on the case that breaks it (the longest name, the late item, the empty result). Convergence: no single book states the rule as one; feedback from the person who picked the look named it, and the three jointly entail it. Credit: Damir Sokolovsky, unslop (CC BY 4.0), for the adopted sentences of this rule."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Every name, value and label on the screen belongs to the product's world: real or realistic names, values with their units, dates that fit. (b) Counts reconcile: a total equals the sum of the rows shown, or states the rest (\"", .num .example "12 of 240", .text "\"). `[derived]` One figure, one value, one wording: list every figure shown twice (a tile and its tooltip, a chart peak and its caption), and a pair that differs = fail; the totals of a fixed dataset are computed outside the screen's code and checked against tile, chart and table; a second occurrence of a figure is a tooltip or a drill, never a second claim; a price, an hour or an address has one wording everywhere. (c) A list shows the item count of a typical account, not three rows. (d) One state worth seeing is on the screen (an alert, a late item, an empty result). (e) Filler = fail: lorem text, \"Item ", .num .example "1", .text "\", \"Test user\", repeated rows, a stock sample name of the checklist `machine-made-marks.md` (in this folder). (f) No invented specific: every figure is given by the brief or marked as sample data, a text field with no value is empty, and a figure with no data shows its dash (", .ref .DATA_8, .text "). `[derived]` Each \"", .num .example "10,000+", .text " teams\", \"", .num .example "10x", .text " faster\", review, rating, testimonial or customer logo has a source in the brief, or it is removed; copy comes from a fact sheet, and a section with no true material is left out; quoted text is copied exactly from a named source, with no effect on it; sample figures are uneven where real ones are (", .num .example "212", .text ", ", .num .example "38%", .text "). Where the mark stands: in a design comp the sample values are listed in the design record, never noted on the page; in the shipped product, sample data under an empty state carries a visible SAMPLE mark and a way to hide it, and never stands beside real figures."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A customer list of three rows under stock sample names, a total of 1,240 above rows that sum to 310, and a badge \"3x faster\" that nobody measured. \"Loved by 50,000 teams\" with no source; sample charts among real tiles; a tile that says 1,204 orders while the busiest-day tooltip implies 1,240."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Forty rows with the names, amounts and dates of the product's own world, one of them late and marked, a total that equals the rows, and an empty note field left empty. The unsourced claim removed; sample data behind a \"Sample · Hide\" bar; tile and chart both read 1,204, checked by a fixed fixture."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10 ladder).",
      head := [.text " ([derived] — no single book states the rule directly)"],
      lines := [
      .rung true 0 "0" [.text " — filler stands as content (lorem text, \"Item ", .num .example "1", .text "\", three identical rows), OR a figure was invented to look specific ", .source "*([derived])*", .text "."],
      .rung true 3 "3" [.text " — the content is shaped like the product, but a stock sample name remains or the counts do not reconcile ", .source "*([derived])*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " names, values with units and labels of the product's own world; counts reconcile; no filler and no invented specific ", .source "*([derived])*", .text "."],
      .rung true 6 "6" [.text " — a list shows the item count of a typical account ", .source "*([derived])*", .text "."],
      .rung true 7 "7" [.text " — one state worth seeing is on the screen (an alert, a late item, an empty result) ", .source "*([derived])*", .text "."],
      .rung true 8 "8" [.text " — the hard cases are in the sample: the longest name, the largest amount, a missing value left empty ", .source "*([derived])*", .text ".; a figure shown in two places reads the same in both ", .source "*([derived])*"],
      .rung true 9 "9" [.text " — every figure traces to the brief or is marked as sample data ", .source "*([derived])*", .text ". (listed in the record for a comp; a visible SAMPLE mark with a hide in the product), and every claim of count, speed, popularity or praise carries its source ", .source "*([derived])*"],
      .rung true 10 "10" [.text " — a user of the product, shown the screen, finds nothing that could not stand in their own account ", .source "*([derived])*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived principle with no direct expert weight line; seeded by ", .ref .DATA_4, .text " (high) and ", .ref .DATA_7, .text " (high); set at med until a review run shows its effect on the scores."] } ]
  gap := [""]
}

def DATA_13 : Rule := {
  id := .DATA_13
  title := "A monitoring screen answers its question"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A dashboard is built from one written question, the ", .val .dataMonitorFigures 0 [.num 0, .sep " to ", .num 1], .text " figures that answer it, and each problem shown as a number with its action `[derived]`. It serves an overview, then what needs attention, then a closer look, then the act, in that order (", .ref .DATA_3, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from outside sources, no book: the dashboard-design-skill and unslop. Mechanism: a screen with no written question has no test for what belongs on it, so every figure competes and none answers."],
      lines := [
      .bullet [.text "Credit: Damir Sokolovsky, unslop (CC BY 4.0), for the adopted sentences of this rule."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") The design record holds the question, the figures and the rules that make a problem; every figure above the fold maps to the question. (", .num .marker "2", .text ") The screen serves overview, what needs attention, closer look and act, in that order; each problem carries its action on it or beside it. (", .num .marker "3", .text ") The headline figures and the problem view fit ", .val .dataMonitorViewport 0 [.num 0, .sep "x", .num 1], .text " with no scroll. (", .num .marker "4", .text ") One chart is clearly the largest: two charts within ", .val .dataLeadChartMargin 0 [.num 0, .sep "%"], .text " of each other in area = flag. (", .num .marker "5", .text ") A chart type or a view toggle changes only when the question changes. (", .num .marker "6", .text ") An admin tool is a table with filters and one strip of headline figures at most."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Eight equal charts, each of a different type, and no stated question."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Who needs a reminder today?\": four figures, one table of late payers, and \"Remind\" on each row."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " no written question, and the figures on the screen answer none"],
      .rung false 3 "3" [.text " — a question is written, but figures above the fold do not map to it, or a problem carries no action"],
      .rung false 5 "5 — THRESHOLD:" [.text " the record holds the question, the figures and the problem rules; every figure above the fold maps to the question; each problem carries its action"],
      .rung false 7 "7" [.text " — + the headline figures and the problem view fit the first screen with no scroll, and one chart is clearly the largest"],
      .rung false 10 "10 — ✓" [.text " every check of the test holds: overview, attention, closer look and act in that order, and a chart type that changes only with the question"],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived from outside sources, with no book weight line."] } ]
  gap := [""]
}

def DATA_14 : Rule := {
  id := .DATA_14
  title := "Chart interaction"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A chart's hover gives the exact value first, its hover target is the whole column, and its legend is a control `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from an outside source, no book: the dashboard-design-skill. It builds on ", .ref .DATA_4, .text " and ", .ref .DATA_6, .text ". Mechanism: a reader hovers to read one exact value; a date first, a thin target or a dead legend each adds a step before it."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") A tooltip leads with the exact value, then a muted date line, then the earlier value and the change when it compares. (", .num .marker "2", .text ") Hovering the empty space above a short bar selects it, and the same column takes keyboard focus. (", .num .marker "3", .text ") Hovering a bar swaps the card's headline and its label, and leaving restores both. (", .num .marker "4", .text ") A breakdown tooltip lists ", .val .dataTooltipContributorsMax 0 [.num 0], .text " contributors at most, then \"Other\". (", .num .marker "5", .text ") Hovering a legend entry highlights its mark, and the other marks turn grey, never hidden. (", .num .marker "6", .text ") The glance, interactive and expanded forms of a chart show the same series and the same selection. (", .num .marker "7", .text ") A vertical swipe over a chart scrolls the page."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A tooltip that opens with the date; a chart that traps the page scroll on a phone."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The tooltip reads \"€4,210 · Tue 12 Nov · was €3,980\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the tooltip hides the exact value, or the chart traps the page scroll"],
      .rung false 5 "5 — THRESHOLD:" [.text " every tooltip leads with the exact value, the whole column is the hover target, and a vertical swipe scrolls the page"],
      .rung false 7 "7" [.text " — + the legend highlights on hover, and a breakdown tooltip stops at its cap, then Other"],
      .rung false 10 "10 — ✓" [.text " every check of the test holds, across the glance, interactive and expanded forms"],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived from an outside source, with no book weight line."] } ]
  gap := [""]
}

def DATA_15 : Rule := {
  id := .DATA_15
  title := "Special chart forms"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A measure against a target is a bullet graph, a step flow is bars of equal height, and a map leads only when place is the question `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived from an outside source, no book: the dashboard-design-skill. Mechanism: length reads more exactly than an angle or a slanted edge (", .ref .DATA_11, .text "), so a gauge, a dial and a trapezoid funnel hide the comparison they promise."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") A measure against a target is a bullet graph: a bar from zero a third of the track high, a short target line, and ", .val .dataBulletRanges 0 [.num 0, .sep " to ", .num 1], .text " grey ranges; a radial gauge or a dial for it = fail. (", .num .marker "2", .text ") A step flow is horizontal bars of equal height, each as wide as its share of the first step, ", .val .dataFlowStepsMax 0 [.num 0], .text " steps at most; a trapezoid funnel = fail. (", .num .marker "3", .text ") A cohort grid leaves future cells blank and ends with a median row. (", .num .marker "4", .text ") A total in a few ordered parts is one row of pills sized by share, ", .val .dataPartPillHeight 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " high. (", .num .marker "5", .text ") A map leads only when place is the question; it uses one sequential scale, a no-data grey unlike the palest class, and a ranked list beside it. (", .num .marker "6", .text ") A run-time view draws every step on one shared time axis, with only the failed step in a warm colour."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A speedometer gauge for the monthly target; a trapezoid funnel."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A bullet graph for the target; the funnel as four bars of equal height."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a target drawn as a gauge or a dial, or a step flow drawn as a trapezoid funnel"],
      .rung false 5 "5 — THRESHOLD:" [.text " every target is a bullet graph, and every step flow is bars of equal height within its step cap"],
      .rung false 7 "7" [.text " — + cohort grids, rows of parts and maps follow their checks"],
      .rung false 10 "10 — ✓" [.text " every check of the test holds on every special chart of the surface"],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived from an outside source, with no book weight line."] } ]
  gap := [""]
}

def DATA_16 : Rule := {
  id := .DATA_16
  title := "What is expected looks unlike what happened"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A forecast, a plan or a booked amount never looks like a measured one. It is dashed or paler than the past, the point of today is marked, its range is shown where the method gives one, and its distance to the target stands in figures."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): a forecast is dashed, has a named range, and fills the smaller part of the time axis."],
      .bullet [.text "Two of the five picked dashboards show one: pale bars after a dark bar of this week, and a dashed line after a solid one `[derived]`."],
      .bullet [.text "Mechanism: a line that goes on in the same ink claims that tomorrow is known."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Cover the key and ask a stranger to point at the place where the measured part ends. A forecast in the same ink as the past = fail. The words of the chart say when it was made. With no range known, the chart says so. A case that changes the result (\"if this order slips\") is a line of its own with its name on it."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " One solid line from January to December, in the month of June."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Solid to the point of today, then dashed inside a pale band, with \"ends at ", .num .example "4.8M", .text ", ", .num .example "0.2M", .text " over target\" at its end."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a guess is drawn as a fact `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the expected part differs in line or tone, and today is marked `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the range gets narrower as facts arrive, and the one thing that could change the result is named on the chart `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3): money and staff are planned on it."] } ]
  gap := [""]
}

def DATA_17 : Rule := {
  id := .DATA_17
  title := "A map shows rates, groups its points and names its source"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " An area of a map is filled by a rate or a share, never by a raw count. A raw count is a circle on its place. Points that would cover each other become one mark with their number, which opens. The ground of the map is muted, and its source is named."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): areas take rates, totals take circles, crowded points are grouped, and the credit of the map is shown."],
      .bullet [.text "Mechanism: a large empty region looks important by its size, and a region with many people always looks worst in raw counts. ", .ref .DATA_15, .text " says when a map may lead at all."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Name the number behind each filled area: a count = fail. Zoom out until points meet: they merge, show their number, and open by a press and by the keyboard. The data is the strongest layer and the streets are pale. The date and the source stand on the map. The same facts exist as a list beside it (", .ref .A11Y_2, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The biggest region is the darkest, since most people live there."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Late deliveries per hundred orders fill the areas; a circle with ", .num .example "48", .text " opens into its stops."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " areas are filled by raw counts `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " rates fill the areas, crowded points are grouped, the ground is pale and the source is named `[derived]`."],
      .rung false 10 "10 — ✓" [.text " map and list show the same items, and a press on one marks the other `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): on every map that carries data."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "data-and-money-legibility.md"
  blocks := [prose1, .rule DATA_1, .rule DATA_2, .rule DATA_3, .rule DATA_4, .rule DATA_5, .rule DATA_6, .rule DATA_7, .rule DATA_8, .rule DATA_9, .rule DATA_10, .rule DATA_11, .rule DATA_12, .rule DATA_13, .rule DATA_14, .rule DATA_15, .rule DATA_16, .rule DATA_17] }

end DesignRules.Lib.DataAndMoneyLegibility
