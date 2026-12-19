import DesignRules.Basic

/-! The rule file `layout-balance-composition.md` as source. -/

namespace DesignRules.Lib.LayoutBalanceComposition
open DesignRules

def prose1 : Block := .prose [
  [.text "# Layout, Balance & Composition"],
  [],
  [.text "The \"imbalance / left-heavy / one region loud, another thin\" failure family. Pillars: 1, 4."],
  [],
  [.text "---"],
  []
]

def LAY_1 : Rule := {
  id := .LAY_1
  title := "Balance: visual weight distributed, not lopsided"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A layout's visual weight (size, density, saturation) should feel counterbalanced across the composition; a heavy region beside a near-empty region of similar size, with no compositional intent, reads unfinished."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces (pp.211–214) treats size, position, density, and background contrast as four independent importance signals, p.211, p.213, p.214. Mechanism: because each lever signals importance on its own, an unbalanced distribution of those signals across regions is itself a message — the loud region claims importance the content may not merit."],
      .bullet [.text "Designing Interfaces' critique of a real weather page makes imbalance reviewable, p.223, on Weather Underground's \"jumbled visual hierarchy\". Mechanism: competing/lopsided focal weight dilutes every focal point."],
      .bullet [.text "Universal Principles \"Symmetry\", p.234. Mechanism: balance is processed pre-verbally as figure-simplicity — uncompensated asymmetric mass is why \"unbalanced\" registers before the viewer can say why."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Split the screen into its major regions; score each for content density and salience (rough ink/area). A region carrying ", .val .layRegionWeightRatioMax 0 [.sep ">~", .num 0, .sep "×"], .text " a similar-sized sibling's weight with no framing intent (no deliberate negative space around a focal point) = fail. Mirror-line overlay (UP p.", .num .source "234", .text "): every heavy element on one side needs an equivalent-weight counterpart or a deliberate counterpoint element per the Rule-of-Thirds counterpoint technique (UP p.", .num .source "208", .text "). Count strong focal points: ", .val .layFocalPointsMax 0 [.sep ">", .num 0], .text " simultaneous high-contrast focal points outside the intended reading path = flow defect (DI p.", .num .source "221–222", .text "). `[derived]` In a row of tiles, the emptiest tile holds about ", .val .layTileFillMin 0 [.num 0, .sep "%"], .text " or more of the content of the fullest one."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " All content and controls piled into the left half of a work screen; the right rail holds two lonely chips; nothing about the composition intends the emptiness — the mirror-line overlay shows one side at several times the other's ink with no counterweight."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " List on the left, the selected item's full assessment filling the right, decision summary anchoring the bottom — each region loaded to its job, weights roughly countered across the centerline."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-16, KR-06; DI Fig. 4-2/4-4/4-5 (size/density/background levers, pp.211–214); DI Fig. 4-19 (jumbled hierarchy, p.223)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " one loaded half beside a near-empty similar-sized half with no counterpoint element and no framing intent; the mirror-line overlay shows one side at several times the other's ink ", .source "*(source: Universal Principles Symmetry p.234; Designing Interfaces size/density/background levers pp.211–214)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "≥2", .text " similar-sized region pairs where one carries ", .val .layRegionWeightRatioMax 0 [.sep ">~", .num 0, .sep "×"], .text " the other's ink/area weight without framing intent ", .source "*(source: Designing Interfaces density p.213; Universal Principles p.234)*", .text " `[derived: DI+UP — pair-count granularity]`."],
      .rung false 3 "3" [.text " — exactly one offending ", .val .layRegionWeightRatioMax 0 [.sep ">~", .num 0, .sep "×"], .text " region pair remains; the rest of the composition is countered ", .source "*(source: Designing Interfaces pp.211–214)*", .text " `[derived: DI+UP]`."],
      .rung false 4 "4" [.text " — no offending region pair, but ", .num .rung "≥1", .text " heavy element still sits uncompensated across the mirror line (no counterpart, no counterpoint element) ", .source "*(source: Universal Principles Symmetry p.234; Rule-of-Thirds counterpoint p.208)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " no similar-sized region pair ", .val .layRegionWeightRatioMax 0 [.sep ">~", .num 0, .sep "×"], .text " without framing intent AND every heavy element has an equivalent-weight counterpart or a deliberate counterpoint element under the mirror-line overlay ", .source "*(source: Universal Principles pp.208, 234; Designing Interfaces pp.211–214)*", .text "."],
      .rung false 6 "6" [.text " — + where ", .val .layFocalPointsMax 0 [.sep ">", .num 0], .text " strong high-contrast focal points exist, the intended primary still wins the squint test unambiguously ", .source "*(source: Designing Interfaces p.223 \"How many focal points are there…\")*", .text "."],
      .rung false 7 "7" [.text " — + ", .val .layFocalPointsMax 0 [.sep "≤", .num 0], .text " strong high-contrast focal points, all on the intended reading path ", .source "*(source: Designing Interfaces pp.221–222)*", .text "."],
      .rung false 8 "8" [.text " — + the loudest region (by size/density/background contrast) holds the most important content ", .source "*(source: Designing Interfaces pp.211–214)*", .text "."],
      .rung false 9 "9" [.text " — + quiet regions hold correspondingly minor content — every region's loudness level matches its content's importance, none louder than its content merits ", .source "*(source: Designing Interfaces p.211 \"'I'm just a footer'\")*", .text "."],
      .rung false 10 "10 — ✓" [.text " each region loaded exactly to its job with weights countered across the centerline; the squint test names the intended primary instantly and the page's answer to \"what does this page say is important?\" matches the actual informational priority end-to-end ", .source "*(source: Designing Interfaces pp.210–214, 223; Universal Principles p.234)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " high (3) — DI rates the size/position/density/background lever set high; UP rates Symmetry low (disagreement noted; DI is the direct grounding for balance-as-importance-signal, UP's low weight targets symmetry-as-aesthetics)."] } ]
  gap := [""]
}

def LAY_2 : Rule := {
  id := .LAY_2
  title := "Symmetry and deliberate asymmetry"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Symmetric arrangements read as stable and are recognized/recalled better; use simple symmetry when clarity matters, and give intentional asymmetry a counterweight."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles, p.234 And the functional payoff, not just the aesthetic one, p.234 Mechanism: symmetry lowers perceptual complexity, so symmetric compositions win attention, recognition, and recall by default."],
      .bullet [.text "The book gives three testable symmetry types — reflection (across a mirror line), rotation (around a shared center), translation (repetition across space) (pp.234–235) — turning \"balanced\" from a taste word into a classification."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Classify which symmetry type the composition uses (reflection / rotation / translation). For reflection symmetry, overlay the layout's mirror line: does every element on one side have an equivalent-weight counterpart on the other, OR is there a stated counterpoint composition (", .ref .LAY_3, .text ")? Neither = the literal, testable form of an \"unbalanced\" complaint — not a subjective call. On an app screen `[derived]`: centring is for one short block; running content aligns to a small set of left edges (", .ref .LAY_5, .text "). A screen whose every block sits centred on the page axis (a centred title over a centred row of equal cards) is symmetric by default and not by choice = flag (", .ref .LAY_11, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Dense imagery and content on one side of the centerline, near-empty space opposite, with no counterbalancing element and no design rationale (not a deliberate rule-of-thirds composition)."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Content weight mirrored across the layout's centerline (simple reflection symmetry), or — if asymmetry is intentional — a smaller counterpoint element added on the light side per the Rule of Thirds' counterpoint technique."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-16 (p.235 — Notre Dame façade annotated with combined reflection/translation/rotation symmetries)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " dense content block one side, near-empty space opposite, no counterbalancing element, no stated design rationale, unclassifiable as any symmetry type ", .source "*(source: Universal Principles Symmetry p.234)*", .text "."],
      .rung false 2 "2" [.text " — classifiable as accidental asymmetry with only partial counterbalance and a visible residue ", .source "*(source: Universal Principles p.234)*", .text " `[derived: granularity within UP's ", .num .source "0/3", .text " band]`."],
      .rung false 3 "3" [.text " — some counterbalancing exists but the weight distribution across the mirror-line is still visibly uneven ", .source "*(source: Universal Principles p.234)*", .text "."],
      .rung false 4 "4" [.text " — mirror-line overlay shows every element with a counterpart except one minor unmatched element ", .source "*(source: Universal Principles p.234)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " mirror-line overlay check passes — either genuine reflection symmetry (equivalent weight both sides) or a deliberate counterweight element compensating for intentional asymmetry ", .source "*(source: Universal Principles p.234)*", .text "."],
      .rung false 6 "6" [.text " — + the symmetry type is explicitly classifiable (reflection/rotation/translation) and matches the composition's intent ", .source "*(source: Universal Principles pp.234–235)*", .text "."],
      .rung false 7 "7" [.text " — + where asymmetry is intentional, the counterweight sits at the Rule-of-Thirds opposing intersection, not just anywhere light *(source: Universal Principles p.", .num .source "208", .text ", cross-referenced with ", .ref .LAY_3, .text ")*."],
      .rung false 8 "8" [.text " — + no residual minor-unmatched elements remain anywhere along the mirror line ", .source "*(source: Universal Principles p.234)*", .text " `[derived]`."],
      .rung false 9 "9" [.text " — + the symmetry type is combined with clear compositional intent, verified via overlay across more than one axis (e.g. reflection + rotation) ", .source "*(source: Universal Principles pp.234–235)*", .text "."],
      .rung false 10 "10 — ✓" [.text " matches the book's own Notre-Dame standard — multiple symmetry types (reflection, translation, rotation) combined deliberately and legibly, verified via overlay ", .source "*(source: Universal Principles p.235)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — UP weights Symmetry low (sole scoring source)."] } ]
  gap := [""]
}

def LAY_3 : Rule := {
  id := .LAY_3
  title := "Rule of thirds — and its centering exception"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Place the primary element on a thirds intersection for dynamic asymmetric balance — but center it when it is already dominant AND reinforced by surrounding space/elements."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles, p.208 Mechanism: intersection placement produces asymmetric tension that reads as deliberate rather than accidental."],
      .bullet [.text "The exception is explicit, p.208 The book's own Ali–Liston photo is centered correctly only because the surrounding ring ropes/crowd reinforce the fallen fighter's centrality (p.209). The counterpoint technique balances an off-center primary with a secondary element at the opposite intersection (p.208)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Identify the single most visually/informationally dominant element: (a) already reinforced by symmetric surrounding space/elements → center it; (b) sitting in neutral/asymmetric space → place it on one of the ", .val .layThirdsIntersections 0 [.num 0], .text " thirds intersections. A dominant element dead-center with NO reinforcing surrounding symmetry (neither condition satisfied) = candidate defect."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A dashboard's hero metric — a large number weakly reinforced by asymmetric whitespace — sits dead-center of a wide layout, leaving large, unbalanced empty margins on both sides with no compositional justification."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The metric moved to a rule-of-thirds intersection, paired with a smaller supporting sparkline at the counterpoint intersection to balance the composition."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-08 (p.209 — Ali–Frazier photo, thirds grid overlay, vs Ali–Liston photo, correctly centered instead)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " the dominant element sits dead-center with neither reinforcing symmetric surrounding elements NOR rule-of-thirds placement — unbalanced with no compositional justification ", .source "*(source: Universal Principles pp.208–209)*", .text "."],
      .rung false 2 "2" [.text " — placed near but not on a thirds intersection (off by more than a gridline's width, within ", .num .rung "~10%", .text " of frame), with no reinforcement and no counterpoint ", .source "*(source: Universal Principles p.208)*", .text " `[derived: granularity within UP's ", .num .source "0/3", .text " band]`."],
      .rung false 3 "3" [.text " — placed near but not on a rule-of-thirds intersection, with no counterpoint element to balance the composition ", .source "*(source: Universal Principles p.208)*", .text "."],
      .rung false 4 "4" [.text " — placement OR counterpoint condition is met but not both, and orphaned unbalanced margins remain ", .source "*(source: Universal Principles pp.208–209)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the dominant element is either (a) centered because it's reinforced by symmetric surrounding space/elements, or (b) placed on a rule-of-thirds intersection when the surrounding space is neutral/asymmetric ", .source "*(source: Universal Principles p.208)*", .text "."],
      .rung false 6 "6" [.text " — + no large unbalanced empty margins remain on either side of the placement ", .source "*(source: Universal Principles p.209)*", .text "."],
      .rung false 7 "7" [.text " — threshold met and a counterpoint element balances the composition at the opposing intersection where appropriate ", .source "*(source: Universal Principles p.208)*", .text "."],
      .rung false 8 "8" [.text " — + the counterpoint sits precisely at the opposing intersection and margins read symmetric ", .source "*(source: Universal Principles p.208)*", .text " `[derived]`."],
      .rung false 9 "9" [.text " — the strategy choice (thirds vs. reinforced centering) is driven by genuine reinforcement analysis, not default habit ", .source "*(source: Universal Principles pp.208–209)*", .text "."],
      .rung false 10 "10 — ✓" [.text " matches the book's own Ali–Frazier/Ali–Liston standard — the correct compositional strategy is chosen based on genuine reinforcement analysis, verified via grid overlay ", .source "*(source: Universal Principles p.209)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — UP weights Rule of Thirds low (sole scoring source)."] } ]
  gap := [""]
}

def LAY_4 : Rule := {
  id := .LAY_4
  title := "Don't fill the width just because you have it"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " If a component's natural width is ", .val .layNaturalWidth 0 [.num 0, .sep "–", .num 1, .sep "px"], .text ", use that with a max-width; stretching to viewport width makes content harder to interpret, and no section is obliged to match a full-bleed sibling's width. The app shell is no such component: it fills the window up to ", .val .layShellWidth 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", while each component inside it keeps its natural width."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.76 Mechanism: width beyond the content's natural measure adds scanning distance and visual looseness without adding information."],
      .bullet [.text "On matching siblings, p.78 Mechanism: consistency of width is not a design goal; per-element fitness is."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Measure the component's content width vs. its container width: content complete and legible at ", .val .layNaturalWidth 0 [.num 0, .sep "–", .num 1, .sep "px"], .text " while the container stretches past ", .val .layStretchViewport 0 [.sep "~", .num 0, .sep "px"], .text " viewport width = over-widened; apply a max-width equal to the content's natural comfortable width. Line length stays in the ", .val .layLineLength 0 [.num 0, .sep "–", .num 1], .text "-character band (", .ref .TYPE_4, .text "). A card/form inside a full-width-nav page need not match the nav's width. `[derived]` The stretch test above reads a component, never the app shell. At ", .val .layWideCheckViewports 0 [.num 0, .sep " and ", .num 1, .sep "px"], .text ", a shell narrower than ", .val .layShellWidth 1 [.num 0, .sep "px"], .text " with an empty band on both sides = flag. A dashboard shows more columns at ", .val .layWideCheckViewports 1 [.num 0, .sep "px"], .text " than at ", .val .layShellWidth 1 [.num 0, .sep "px"], .text ". A settings page or a form page caps near ", .val .layFormPageCap 0 [.num 0, .sep "px"], .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A checkout summary (\"chair — $429.00, Subtotal, Taxes, Total\") stretched across a 1200px+ viewport, a narrow column of right-aligned numbers and one input floating in vast empty gutters; a login card widened to match the nav. An app column of 1100px between two empty bands on an ultrawide screen."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The summary capped at ~600px max-width with intentional margin; the login card a fixed, appropriately-sized card centered on the page background regardless of nav width. The app shell fills the window; at 2560px the dashboard adds a column, and the form keeps 640px."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-18 (pp.76–77 — checkout panel full-width ✗ vs capped ✓; login-card-not-matching-nav example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " a component whose content is legible at ", .val .layNaturalWidth 0 [.num 0, .sep "–", .num 1, .sep "px"], .text " is stretched to fill a ", .val .layStretchViewport 0 [.sep ">", .num 0, .sep "px"], .text " viewport, leaving large empty gutters (the checkout-panel case) ", .source "*(source: Refactoring UI p.76)*", .text "."],
      .rung false 2 "2" [.text " — a max-width exists but is ", .num .rung "≥1.5×", .text " the content's natural width (e.g. ", .num .example "900px", .text " cap for ", .num .example "500px", .text " content) ", .source "*(source: Refactoring UI p.76)*", .text " `[derived: granularity within RU's ", .num .source "0/3", .text " band]`."],
      .rung false 3 "3" [.text " — some max-width applied but still noticeably wider than the content needs ", .source "*(source: Refactoring UI p.76)*", .text "."],
      .rung false 4 "4" [.text " — cap roughly matches the natural width, but running text inside the component exceeds the ", .val .layLineLength 0 [.num 0, .sep "–", .num 1], .text "-character line-length band *(source: Refactoring UI p.", .num .source "76", .text ", cross-referenced with ", .ref .TYPE_4, .text ")* `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " max-width roughly matches the content's natural width — line length holds within the ", .val .layLineLength 0 [.num 0, .sep "–", .num 1], .text "-character band ", .source "*(source: Refactoring UI p.76)*", .text "."],
      .rung false 6 "6" [.text " — + no fixed-purpose component (card/form) is widened solely to match a full-bleed sibling (nav/hero) ", .source "*(source: Refactoring UI p.78)*", .text "."],
      .rung false 7 "7" [.text " — + the cap is applied consistently across at least half the same-class components on the surface ", .source "*(source: Refactoring UI p.78)*", .text " `[derived]`."],
      .rung false 8 "8" [.text " — max-width correctly sized to content across ALL relevant components; a card correctly does NOT stretch to match a sibling full-width nav ", .source "*(source: Refactoring UI p.78)*", .text "."],
      .rung false 9 "9" [.text " — + verified holding on a second screen/surface of the product ", .source "*(source: Refactoring UI p.78)*", .text " `[derived]`."],
      .rung false 10 "10 — ✓" [.text " matches the book's ✓ examples precisely — checkout panel capped ", .num .rung "~600px", .text " with intentional margin, login card staying fixed/centered regardless of a full-width nav beside it ", .source "*(source: Refactoring UI pp.76–78)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " med (2) — RU rates #10 medium (sole scoring source)."] } ]
  gap := [""]
}

def LAY_5 : Rule := {
  id := .LAY_5
  title := "Grids give consistency; fixed-purpose elements get fixed widths"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Base layout on a repeated margin/gutter system so edges land on few shared coordinates — but never give a fixed-purpose element (sidebar, avatar, login card) a percentage just to stay \"on the grid\"."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces, p.216, p.217. Mechanism: a small repeated coordinate set is cheaper to parse than many one-off alignments."],
      .bullet [.text "Refactoring UI, p.90 The failure mode is explicit, p.86 Mechanism: percentage math ties a fixed-purpose element's size to an unrelated variable (viewport), and can even render a card WIDER at a medium breakpoint than a large one."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Count distinct x-coordinates of major block edges across the page: a gridded page uses a small repeated set (", .val .layGridEdgeValues 0 [.sep "~≤", .num 0, .sep "–", .num 1], .text " distinct edge x-values); edges scattered at many one-off x-values = gridless. (b) For any %-width fixed-purpose element, resize the viewport across the full supported range and measure rendered width at both extremes: swing exceeding the element's comfortable min/max bounds (e.g. a sidebar going ", .num .example "200px", .text "→", .num .example "500px", .text ", or a card wider at medium than large) = switch to fixed width, with the sibling content area flexing. (c) `[derived]` Inside one column: no three unrelated leading edges; the cards of one row share one padding; no label that wraps; in a list or a navigation every icon sits in a box of one width, so the left edges of the labels across ", .val .layLabelEdgeRows 0 [.num 0], .text " rows spread ", .val .layLabelEdgeSpread 0 [.sep "≤", .num 0, .sep "px"], .text ", and the gap from icon to label is one value; no lone item in the last row of a grid, and a grid of N items holds N cells, with no empty cell in its middle or at its end; a row of tiles holds ", .val .layTilesPerRow 0 [.num 0, .sep " or ", .num 1], .text " tiles at desktop width (more = flag), of one height within ", .val .layTileHeightSpread 0 [.num 0, .sep "px"], .text ", with their titles on one baseline; it steps its columns ", .val .layTileColumnSteps 0 [.num 0, .sep ", ", .num 1], .text ", then the tile count, at ", .val .layTileStepWidths 0 [.num 0, .sep ", ", .num 1, .sep " and ", .num 2, .sep "px"], .text "; tiles that select a chart sit in one card, parted by hairlines, and that card takes the edge the card edge setting picks (", .ref .DEPTH_3, .text "); fixed bars (top and bottom together) stay well under a third of the height; the content width does not change between two screens of one app without a reason."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Cards at 12/18/15/22px left margins placed by eye; a `width: 25%` sidebar 200px on a laptop (labels wrap/truncate) and 500px on an ultrawide (wasted column). Navigation labels starting at three x-positions because the icons differ in width; six floating tiles of three heights, one half empty, and an empty last cell."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " All edges land on the 8px-grid gutter positions (3–4 shared x-coordinates); the sidebar fixed at 240px, main content flexing on its own internal grid; the login card at `max-width: 500px`. A 20px icon box in every navigation row, the labels on one edge; four tiles of one height in one card, parted by hairlines."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-06 (Fig. 4-8 gridless vs gridded; Fig. 4-10/4-11 margins/gutters, pp.216–217), RU-04 (pp.85–90 sidebar and login-card sequences)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " major block edges scattered across many one-off x-coordinates (margins picked by eye) AND any %-width fixed-purpose element balloons/shrinks well past its comfortable bounds ", .source "*(source: Designing Interfaces p.216; Refactoring UI p.86)*", .text "."],
      .rung false 2 "2" [.text " — a grid is loosely followed for some elements but broken by ", .num .rung "≥30%", .text " of blocks, and percentage sizing still swings, though within ", .num .rung "~1.5×", .text " the comfortable range ", .source "*(source: Designing Interfaces p.217; Refactoring UI p.86)*", .text " `[derived: DI+RU]`."],
      .rung false 3 "3" [.text " — a grid is discernible (distinct edge x-values ", .val .layGridEdgeValues 0 [.sep "≤", .num 0, .sep "–", .num 1], .text ") but ", .num .rung "≥30%", .text " of blocks sit off it; %-width fixed-purpose element still swings past bounds ", .source "*(source: Designing Interfaces p.217; Refactoring UI p.86)*", .text "."],
      .rung false 4 "4" [.text " — distinct edge x-values ", .val .layGridEdgeValues 0 [.sep "≤", .num 0, .sep "–", .num 1], .text " AND the fixed-purpose element is switched to fixed-width/clamp, but the sibling content doesn't yet flex to compensate ", .source "*(source: Designing Interfaces p.217; Refactoring UI p.90)*", .text " `[derived: DI+RU]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " distinct edge x-values across the page ", .val .layGridEdgeValues 0 [.sep "≤", .num 0, .sep "–", .num 1], .text " (a real grid system in use) AND every fixed-purpose element has a fixed width or min/max clamp with sibling content flexing, no swing past comfortable bounds ", .source "*(source: Designing Interfaces p.217; Refactoring UI pp.86–90)*", .text "."],
      .rung false 6 "6" [.text " — + margins and gutters derive from one repeated unit scale (e.g. ", .num .example "8px", .text " multiples) across all page regions ", .source "*(source: Designing Interfaces p.217)*", .text "."],
      .rung false 7 "7" [.text " — + no breakpoint paradox anywhere (a card is never wider at a medium breakpoint than at a large one) ", .source "*(source: Refactoring UI p.90)*", .text "."],
      .rung false 8 "8" [.text " — the unit-scale discipline AND the fixed-width discipline both hold across every relevant page region, not a spot-check ", .source "*(source: Designing Interfaces p.217; Refactoring UI p.90)*", .text "."],
      .rung false 9 "9" [.text " — + verified across a second screen of the product (\"multiple designers... related layouts\") ", .source "*(source: Designing Interfaces p.217)*", .text " `[derived]`."],
      .rung false 10 "10 — ✓" [.text " grid holds across MULTIPLE pages/screens in the product (cross-page harmony) AND fixed sidebar/card sizing never swings or reverses at any breakpoint ", .source "*(source: Designing Interfaces p.217; Refactoring UI pp.86–90)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " high (3) — DI rates grids high (\"structural foundation\"); RU rates #11 medium (disagreement noted; RU's medium scopes only the responsive fixed-width half, DI's high covers the whole grid system)."] } ]
  gap := [""]
}

def LAY_6 : Rule := {
  id := .LAY_6
  title := "Proportions don't scale linearly"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Elements large at large sizes must shrink FASTER than small ones across breakpoints; em-derived headline ratios and linearly-scaled paddings produce components that feel \"zoomed\", not sized. On an app screen `[derived]` this holds between two layouts (desktop and phone); inside one layout every size follows the window by one factor (", .ref .TYPE_1, .text "). A phone layout is redrawn, not shrunk: it shows dense content in fewer rows and columns, and its breakpoints sit where the content breaks."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.94 Mechanism: perceptual \"right size\" is context-dependent, not ratio-dependent — a ratio correct at one body size has no claim at another."],
      .bullet [.text "On em-relative sizing, p.92"],
      .bullet [.text "Applied to component internals, p.95 — button families need disproportionate padding to genuinely feel larger/smaller."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Compute the headline:body px ratio at desktop and at mobile: a constant ratio (e.g. always exactly ", .num .example "2.5×", .text ") across breakpoints = proportional-scaling flag (between two layouts, such as desktop and phone; inside one layout the sizes follow the window by one factor: ", .ref .TYPE_1, .text " `[derived]`); the ratio should compress at small sizes (from ", .val .layHeadlineRatioDesktop 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "×"], .text " desktop toward ", .val .layHeadlineRatioMobile 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3, .sep "×"], .text " mobile). Button-size families: padding growth must exceed font-size growth at the large end and shrink faster at the small end (e.g. ", .num .example "28px", .text "-font button at ", .num .example "15px/30px", .text " padding vs ", .num .example "12px", .text "-font button at ", .num .example "6px/8px", .text "). The rungs below read \"per breakpoint\" on an app screen as per layout (desktop, phone) `[derived]`: inside one layout no size is hand-set per window width. `[derived]` A preview or a table set on a phone with `transform: scale` under ", .val .layPhoneScaleMin 0 [.num 0], .text " = fail. A breakpoint with no change of content at it, or a desktop-first cascade of `max-width` queries, = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A `2.5em` headline against an 18px desktop body renders 35px over the deliberately-reduced 14px mobile body — oversized; four button sizes at pure `em` padding (`0.75em 1em`) reading as one button zoomed. A dashboard preview zoomed down to 40% on a phone."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The mobile headline hand-set to 20–24px (≈1.5–1.7× the 14px body, independent of the desktop ratio); the large button given disproportionately more padding, the small disproportionately less, so each size genuinely feels its scale. The phone shows two tiles and one chart, redrawn for its width."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-19 (pp.92–95 — CoffeeKit headline pair; four-button linear vs disproportionate-padding strip)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " a headline defined relative to body text keeps an identical ratio (e.g. always ", .num .example "2.5×", .text ") across desktop and mobile, becoming oversized once body text shrinks, OR a component's internal proportions scale purely linearly with font-size across sizes ", .source "*(source: Refactoring UI p.92)*", .text "."],
      .rung false 2 "2" [.text " — the ratio compresses only slightly (toward ", .num .rung "~2.2×", .text "), still measurably oversized ", .source "*(source: Refactoring UI p.92)*", .text " `[derived: granularity within RU's ", .num .source "0/3", .text " band]`."],
      .rung false 3 "3" [.text " — the ratio compresses somewhat at the small end but not enough (headline still noticeably oversized relative to the mobile body) ", .source "*(source: Refactoring UI p.92)*", .text "."],
      .rung false 4 "4" [.text " — the ratio compresses close to the target range but the component size family is still linear at one end ", .source "*(source: Refactoring UI pp.92, 95)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the ratio meaningfully shrinks at the small end (from ", .val .layHeadlineRatioDesktop 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "×"], .text " toward ", .val .layHeadlineRatioMobilePass 0 [.sep "~", .num 0, .sep "×"], .text "), and the size family shows disproportionate differentiation at at least one end ", .source "*(source: Refactoring UI pp.92, 95)*", .text "."],
      .rung false 6 "6" [.text " — + the ratio compression trends further toward the ", .val .layHeadlineRatioMobile 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3, .sep "×"], .text " mobile target ", .source "*(source: Refactoring UI p.92)*", .text "."],
      .rung false 7 "7" [.text " — + the headline/component is genuinely hand-set per breakpoint/size rather than derived from a fixed ratio ", .source "*(source: Refactoring UI p.95)*", .text "."],
      .rung false 8 "8" [.text " — + the size family is disproportionate at BOTH ends (padding grows faster than font-size at the large end AND shrinks faster at the small end) ", .source "*(source: Refactoring UI p.95)*", .text "."],
      .rung false 9 "9" [.text " — + key sizes are explicit per-breakpoint values, not derived from a single ratio/em chain, verified across the full family ", .source "*(source: Refactoring UI p.95)*", .text "."],
      .rung false 10 "10 — ✓" [.text " matches the book's ✓ examples — mobile headline hand-set to ", .num .rung "20–24px", .text " (", .val .layHeadlineRatioMobile 0 [.sep "≈", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3, .sep "×"], .text " the ", .num .rung "14px", .text " body, not ", .num .example "2.5×", .text "), button family with disproportionate hand-tuned padding across sizes ", .source "*(source: Refactoring UI pp.92–95)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " med (2) — RU rates #12 medium (sole scoring source)."] } ]
  gap := [""]
}

def LAY_7 : Rule := {
  id := .LAY_7
  title := "Structural skeleton, not one undifferentiated mass"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A screen's informational load is carried by a real frame — distinct labeled zones with jobs and overflow rules — not one dense block (mass) nor thin chrome with no internal structure (shell, which breaks the first time content varies)."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles \"Structural Forms\", p.232 Mechanism: frames take load through organized members; the other two forms carry load only incidentally."],
      .bullet [.text "Shell's explicit weakness, p.232 Applied analogically to information architecture: border-and-shadow \"structure\" with no internal zones resists only the exact content it was styled around — shell-brittle (pp.232–233)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Name each region's single job in one phrase; a region with no job, or one region doing all jobs, fails. (b) Stress test: inject an edge-case content length (very long AND very short) — a frame-structured layout degrades gracefully (defined zones and overflow rules absorb it); a shell layout (chrome with no internal skeleton) breaks."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A card whose only \"structure\" is a border and drop-shadow around free-flowing content — inserting one much-longer text value than the design was tested with destroys the layout, because there was never an internal frame holding the content."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The card has a defined internal frame — header zone, body zone with explicit max-height + overflow behavior, footer zone — so content variance is absorbed by the frame's own rules, not by the border/shadow shell."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (analogical; UP p.233 diagrams — Statue of Liberty iron frame, Icosa shelters, Geocell wall — optional)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " a component's apparent structure is purely decorative chrome (border/shadow) with no internal skeleton — an edge-case content-length test breaks the layout entirely ", .source "*(source: Universal Principles Structural Forms p.232)*", .text "."],
      .rung false 2 "2" [.text " — some internal structure exists but is only a partial frame, missing overflow rules for some zones ", .source "*(source: Universal Principles p.232)*", .text " `[derived: granularity within UP's ", .num .source "0/3", .text " band]`."],
      .rung false 3 "3" [.text " — some internal structure exists but doesn't hold under edge-case content (partial frame, missing overflow rules for some zones) ", .source "*(source: Universal Principles p.232)*", .text "."],
      .rung false 4 "4" [.text " — most regions have nameable jobs, but ", .num .rung "≥1", .text " region is jobless or an overflow rule is missing ", .source "*(source: Universal Principles p.232)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the component has a defined internal frame (labeled zones, explicit overflow/max-height rules) that absorbs varying content length without breaking — passes the edge-case insertion test ", .source "*(source: Universal Principles p.232)*", .text "."],
      .rung false 6 "6" [.text " — + every region's single job is stateable in one phrase, no jobless or duplicate regions ", .source "*(source: Universal Principles p.232)*", .text "."],
      .rung false 7 "7" [.text " — + both a long AND a short/empty content stress test pass gracefully ", .source "*(source: Universal Principles pp.232–233)*", .text "."],
      .rung false 8 "8" [.text " — threshold met across ALL components of this class in the product, not just the one audited instance ", .source "*(source: Universal Principles p.232)*", .text "."],
      .rung false 9 "9" [.text " — + verified under the most extreme realistic content, per the Normal-Distribution ", .val .layPercentileBand 0 [.num 0, .sep "st/", .num 1, .sep "th"], .text "-percentile standard ", .source "*(source: Universal Principles pp.166, 232)*", .text " `[derived: cross-read with Normal Distribution]`."],
      .rung false 10 "10 — ✓" [.text " matches the book's own frame-structure standard (Eiffel's iron skeleton) — the internal organization is genuinely load-bearing, verified under the most extreme realistic content the book's Normal-Distribution ", .val .layPercentileBand 0 [.num 0, .sep "st/", .num 1, .sep "th"], .text "-percentile standard would demand ", .source "*(source: Universal Principles p.232)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " med (2) — UP rates Structural Forms med (sole scoring source)."] } ]
  gap := [""]
}

def LAY_8 : Rule := {
  id := .LAY_8
  title := "Figure-ground: the focal object must read as foreground"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The intended focal content must separate cleanly and stably from its background; ambiguous figure-ground alternates and confuses."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles, p.96 Mechanism: attention and memory both bind to whatever wins figure status — an element that fails to win it is functionally background."],
      .bullet [.text "Concrete cue, p.96 The other listed cues: definite bounded shape vs shapeless background, nearer implied depth, ground continuing behind the figure. The book's resort-logo case is recalled better simply by moving the name below the horizon line (p.97)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " The focal element satisfies ", .val .layFigureGroundCuesMin 0 [.sep "≥", .num 0], .text " of the ", .val .layFigureGroundCues 0 [.num 0], .text " cues (bounded shape · nearer depth/z-index · lower-region placement · continuous ground behind, no hard seam). Failing all ", .val .layFigureGroundCues 0 [.num 0], .text " = ambiguous figure-ground. Squint test: does the panel detach from the page, or merge with it?"] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A brand/title placed into the busy upper region of an illustration, above the horizon line, competing with the illustration's own weight for figure status; low-contrast cards melting into a similar-toned page."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The title moved to the lower, quiet region of the composition — unambiguous figure, better recalled; cards separated from the page via a lightness shift, or elevation where the picked look uses shadows (see ", .ref .DEPTH_3, .text ")."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-10 (p.97 — Rubin vase; Dalmatian-in-noise; resort logo unstable-top vs stable-bottom placement)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " the focal element satisfies none of the ", .val .layFigureGroundCues 0 [.num 0], .text " cues (no bounded shape, no depth cue, sits in the upper/competing region, ground has a hard seam) — genuinely ambiguous figure-ground ", .source "*(source: Universal Principles p.96)*", .text "."],
      .rung false 2 "2" [.text " — satisfies exactly ", .num .rung "1", .text " of the ", .val .layFigureGroundCues 0 [.num 0], .text " cues, still likely to alternate/compete with the background for attention ", .source "*(source: Universal Principles p.96)*", .text " `[derived: granularity within UP's ", .num .source "0/3", .text " band]`."],
      .rung false 3 "3" [.text " — satisfies ", .num .rung "1", .text " of ", .val .layFigureGroundCues 0 [.num 0], .text " cues, AND a competing non-focal element carries stronger figure cues elsewhere ", .source "*(source: Universal Principles p.96)*", .text " `[derived]`."],
      .rung false 4 "4" [.text " — approaches but does not yet reach ", .val .layFigureGroundCuesMin 0 [.num 0], .text " of ", .val .layFigureGroundCues 0 [.num 0], .text " cues, and under squint/blur the panel still merges with the background ", .source "*(source: Universal Principles p.96)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " satisfies ", .val .layFigureGroundCuesMin 0 [.sep "≥", .num 0], .text " of the ", .val .layFigureGroundCues 0 [.num 0], .text " cues (bounded shape, nearer depth, lower-region placement, continuous ground) — the book's own test threshold ", .source "*(source: Universal Principles p.96)*", .text "."],
      .rung false 6 "6" [.text " — + under the squint/blur test the focal panel detaches from the page ", .source "*(source: Universal Principles p.96)*", .text "."],
      .rung false 7 "7" [.text " — + no non-focal element carries stronger figure cues than the intended focal element ", .source "*(source: Universal Principles p.96)*", .text "."],
      .rung false 8 "8" [.text " — satisfies ", .num .rung "3", .text " of ", .val .layFigureGroundCues 0 [.num 0], .text " cues, verified via a quick recall/attention check (the element is what a viewer names first) ", .source "*(source: Universal Principles p.96)*", .text "."],
      .rung false 9 "9" [.text " — + the recall/attention check is cross-checked against having no competing figure anywhere on the surface ", .source "*(source: Universal Principles p.96)*", .text " `[derived]`."],
      .rung false 10 "10 — ✓" [.text " all ", .val .layFigureGroundCues 0 [.num 0], .text " cues satisfied — matches the book's own corrected resort-logo case (moved below the horizon, unambiguous figure, better-recalled) ", .source "*(source: Universal Principles p.97)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " med (2) — UP rates Figure-Ground med (sole scoring source)."] } ]
  gap := [""]
}

def LAY_9 : Rule := {
  id := .LAY_9
  title := "Content resiliency: design for the distribution, not the modal case"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Layouts must survive real variance — ", .val .layTextExpansion 0 [.num 0, .sep "×"], .text " text expansion, RTL, user font scaling, extreme values — by reflowing/reprioritizing gracefully; review at the distribution's edges (", .val .layPercentileBand 0 [.num 0, .sep "st–", .num 1, .sep "th"], .text " percentile), never just the average. At every width and in every state, nothing overlaps, nothing hides text and nothing runs past the screen."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX, p.61 — with the concrete 1:3 example \"Views\" vs \"Visualizzazioni\" (Fig. 5-5, p.62). Mechanism: any container sized to exact English strings is sized to one point of a wide distribution."],
      .bullet [.text "Laws of UX on font scaling, the ✓ case: Amazon allows for a minimum font size by ordering the quick links by importance and removing the least important as the font grows (p.62) — priority-based degradation, not breakage."],
      .bullet [.text "Universal Principles \"Normal Distribution\", p.166 And the guideline, p.166 Mechanism: variance between the average and the rest of the population IS the variance the design must accommodate — the average is not the preferred design parameter just because it is the most common."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Inject a string ", .val .layTextExpansion 0 [.num 0, .sep "×"], .text " the current English length into any container: no clipping, no sibling overlap, no page horizontal scroll. (b) Simulate max OS/browser text size: lower-priority items reflow, wrap, or hide — never overlap higher-priority content. (c) The test-fixture set explicitly includes ", .val .layPercentileBand 0 [.num 0, .sep "st- and ", .num 1, .sep "th"], .text "-percentile lengths/values (very short and very long names, minimum and maximum realistic amounts, empty and maximal record counts) — a median-only fixture set has validated ", .num .example "~7%", .text " of reality on just ", .num .example "2", .text " dimensions (UP p.", .num .source "166", .text "). (d) `[derived]` At ", .val .layNarrowViewports 0 [.num 0, .sep " and ", .num 1, .sep "px"], .text ", in each state, hit-test the centre of every text box: another opaque element on top = fail. Unintended overlaps of bounding boxes and horizontal overflow both count ", .val .layOverlapMax 0 [.num 0], .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A fixed-width nav with 6 links sized to exact English labels truncating 3 of them mid-word in German (~1.3–2× expansion), no ellipsis or wrap handling; a form tested only with \"John Smith\"-length names and 4-digit amounts breaking on a hyphenated long name and a 7-figure value. A badge sitting on a name at 390px."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The nav drops its lowest-priority 2 links into a \"More\" overflow menu once label width exceeds available space, whatever language triggered it; the test suite includes extreme-length names and amounts and the layout holds at both ends. The badge wraps below the name."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-14 (Figs. 5-5/5-6, pp.61–62), UP-07 (p.167 — percentile chart over the bell curve)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " a fixed-width container clips/truncates mid-word with no ellipsis/wrap when text length triples (English→German/Italian expansion), or a max-font-size setting causes overlap; OR a test suite/design is validated only against \"average\"-length/value inputs ", .source "*(source: Laws of UX pp.61–62; Universal Principles p.166)*", .text "."],
      .rung false 2 "2" [.text " — some overflow handling (ellipsis) exists but meaning is lost, and edge cases are considered on only one axis (length OR value, not both) ", .source "*(source: Laws of UX p.62; Universal Principles p.166)*", .text " `[derived: LU+UP]`."],
      .rung false 3 "3" [.text " — some edge cases considered but not systematically (e.g. long names tested but not extreme amounts, or vice versa) ", .source "*(source: Universal Principles p.166)*", .text "."],
      .rung false 4 "4" [.text " — the ", .val .layTextExpansion 0 [.num 0, .sep "×"], .text " string injection passes on one axis, but max-font-scale reflow is not yet priority-ordered ", .source "*(source: Laws of UX pp.61–62)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " injecting a string ", .val .layTextExpansion 0 [.num 0, .sep "×"], .text " current English length causes no clipping, no sibling overlap, no forced horizontal scroll; at max font-size setting, lower-priority items reflow/wrap/hide rather than overlapping higher-priority content; fixtures span the ", .val .layPercentileBand 0 [.num 0, .sep "st–", .num 1, .sep "th"], .text " percentile on at least one axis ", .source "*(source: Laws of UX pp.61–62; Universal Principles p.166)*", .text ". `[derived]` At ", .val .layNarrowViewports 0 [.num 0, .sep " and ", .num 1, .sep "px"], .text " and in every state, no element covers a text and nothing overflows the screen."],
      .rung false 6 "6" [.text " — + the degradation is graceful and priority-ordered (least-important content drops first) rather than uniform shrinking/scrambling ", .source "*(source: Laws of UX p.62)*", .text "."],
      .rung false 7 "7" [.text " — + the fixture set includes ", .val .layPercentileBand 0 [.num 0, .sep "st- AND ", .num 1, .sep "th"], .text "-percentile cases on BOTH length and value axes (very short/long names, min/max realistic amounts, empty/maximal counts) ", .source "*(source: Universal Principles p.166)*", .text "."],
      .rung false 8 "8" [.text " — threshold met across MULTIPLE input dimensions simultaneously (length AND value AND count), not just one axis ", .source "*(source: Universal Principles p.166)*", .text "."],
      .rung false 9 "9" [.text " — + the layout holds at the extremes across ", .num .rung "≥2", .text " dimensions simultaneously in the same render (e.g. longest name AND maximal value/count together) ", .source "*(source: Universal Principles p.166)*", .text "."],
      .rung false 10 "10 — ✓" [.text " matches the book's own \"accommodate ", .num .rung "98%", .text " of the population\" / Amazon standard — quick-links are organized by importance and progressively removed/collapsed as font size increases, verified across both translation-expansion AND font-scaling axes, holding from ", .val .layPercentileBand 0 [.num 0, .sep "st to ", .num 1, .sep "th"], .text " percentile ", .source "*(source: Laws of UX p.62; Universal Principles p.166)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " high (3) — UP rates Normal Distribution high; LU rates content resiliency medium (disagreement noted; LU's medium carries a single-locale-MVP caveat, UP's high is unconditional)."] } ]
  gap := [""]
}

def LAY_10 : Rule := {
  id := .LAY_10
  title := "[derived] Region-contract test"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A strong composition assigns each region a contract (WHAT lives here, at what disclosure depth) and the contracts partition the task — overview | selected-item detail | outcome/decision. Content in the wrong region is a composition defect even when each element is fine alone."] },
    { kind := .grounding, label := "Grounding (derived — no single book names it; three converge on it).",
      lines := [
      .bullet [.text "Designing Interfaces, p.210; position, density, and background are each independent importance signals (pp.211–214). Mechanism: if placement itself signals meaning, then a region is a semantic slot — content in the wrong slot broadcasts the wrong meaning."],
      .bullet [.text "Universal Principles \"Structural Forms\", p.232 Mechanism: a layout's strength comes from organized members with defined jobs — regions are the struts, and an unassigned region carries no load."],
      .bullet [.text "About Face, orchestration, Ch11, p.250 Mechanism: each screen paces the task — downstream content (detail, outcome) stays downstream, not crowded into the entry region."],
      .bullet [.text "Convergence: all three imply the same reviewable artifact — placement is meaning (DI), regions are load-bearing members (UP), and the task's stages map onto the screen's zones (AF) — so every region must carry a stateable contract and the contracts must jointly cover the task."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " State each region's contract in one phrase; then check three flags: (", .num .marker "1", .text ") an element violating its region's contract (full detail rendered inside the overview region; decision inputs scattered across regions); (", .num .marker "2", .text ") a task output with no home region (the outcome figure floating in a corner chip); (", .num .marker "3", .text ") two regions claiming the same contract, or a region with none. Any flag = composition defect, independent of element-level quality. Cross-check with AF's count: ", .val .layLateControlsMax 0 [.num 0], .text " controls on the first screen that belong only to step ", .val .layLateStepFrom 0 [.num 0, .sep "+"], .text " of the task (p.", .num .source "250", .text ", progressive orchestration)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The overview list also carries full per-item assessments; the outcome figure floats in a corner chip; the right rail has no assigned job — every element individually polished, the composition still unreadable."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Left = the list (identity + status only); right = the selected item's assessment + cost; bottom = the decision with its tally — three contracts, no overlap, nothing homeless."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (structural artifact)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " the screen reads as one undifferentiated mass; multiple regions are contractless or duplicate, and decision inputs are scattered across regions ", .source "*(source: Designing Interfaces p.210 position/signal; Universal Principles p.232 frame members; About Face Ch.11 p.250 orchestration)*", .text " `[derived: three-book convergence, no single book names the principle]`."],
      .rung false 2 "2" [.text " — one region does all the jobs, several misplacements exist, and the outcome has no home ", .source "*(source: DI p.210; UP p.232; AF p.250)*", .text " `[derived]`."],
      .rung false 3 "3" [.text " — exactly one region is contractless, or two regions claim the same contract; one misplaced element exists ", .source "*(source: Designing Interfaces p.210; Universal Principles p.232)*", .text " `[derived]`."],
      .rung false 4 "4" [.text " — contracts are mostly stateable, but the task's output floats in a corner chip with no dedicated region ", .source "*(source: About Face Ch.11 p.250)*", .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every region's contract is stateable in one phrase and the contracts jointly partition the task (overview | detail | outcome, no overlap); zero elements violate their region's contract ", .source "*(source: Designing Interfaces p.210; Universal Principles p.232)*", .text " `[derived]`."],
      .rung false 6 "6" [.text " — + the task's output/decision has a dedicated region, not a floating chip ", .source "*(source: About Face Ch.11 p.250)*", .text " `[derived]`."],
      .rung false 7 "7" [.text " — + ", .val .layLateControlsMax 0 [.num 0], .text " controls on the entry screen belong only to step ", .val .layLateStepFrom 0 [.num 0, .sep "+"], .text " of the task (progressive orchestration) ", .source "*(source: About Face Ch.11 p.250 \"well orchestrated... almost invisible\")*", .text " `[derived]`."],
      .rung false 8 "8" [.text " — all four checks (contract-stateability, no misplacement, outcome-home, progressive orchestration) pass simultaneously ", .source "*(source: DI p.210; UP p.232; AF p.250)*", .text " `[derived]`."],
      .rung false 9 "9" [.text " — + verified on a second screen/flow of the product holding the same contract discipline ", .source "*(source: DI p.217 \"multiple designers... related layouts\" precedent applied analogically)*", .text " `[derived]`."],
      .rung false 10 "10 — ✓" [.text " each region loaded exactly to its contract; the composition's answer to \"what does this page say is important?\" matches the actual task priority end-to-end; downstream content stays downstream per orchestration ", .source "*(source: Designing Interfaces p.210 \"what to do next\"; Universal Principles p.232 frame structures; About Face Ch.11 p.250 \"almost invisible\" orchestration)*", .text " `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " high (3) — derived principle with no direct expert weight line; seeded by DI #4 (visual-hierarchy umbrella, high) and UP Structural Forms (med) — the capstone contract the doc's other principles serve."] } ]
  gap := [""]
}

def LAY_11 : Rule := {
  id := .LAY_11
  title := "[derived] The organisation comes from the content, never from a template"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The way a screen is divided is a reading of its content: two tiers give two columns, a sequence gives a line, a set of true peers gives a list or a table. A centred headline over a row of equal cards, or a grid of same-size cards each with an icon tile, a heading and two lines, is a template laid over the content, and a card is never the default container. A grid of cards that each show a real figure with its own small picture, such as a meter, is a set of true peers and passes."] },
    { kind := .grounding, label := "Grounding (derived — no single book names it; feedback from the person who picked the look named it, and two quotes of this file entail it).",
      lines := [
      .bullet [.text "Refactoring UI, quoted under ", .ref .LAY_4, .text ", p.78 Mechanism: equal cards size every item to its neighbour; the size then says nothing about the item."],
      .bullet [.text "Designing Interfaces, quoted under ", .ref .LAY_1, .text ", p.223 Mechanism: a grid of identical cards answers \"everything, equally\"; the page then says nothing about importance."],
      .bullet [.text "Convergence: a layout that would fit any product unchanged was not derived from this one; the reader recognises the template before the content."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) For every grid of ", .val .layPeerCardGridMin 0 [.sep "≥", .num 0], .text " same-size cards: the items must be true peers (same kind AND same importance); when they are, a list or a table is the first candidate and the grid needs a reason; when they are not, the equal sizes are the template = fail. (b) A card made of an icon tile, a heading and two lines of text, repeated ", .val .layPeerCardGridMin 0 [.sep "≥", .num 0], .text " times on an app screen = fail. Checks (a) and (b) skip a grid whose every card holds a real figure with its picture (a count, its title and its meter); a card of an icon, a heading and two lines still fails. (c) A centred headline over a centred row of equal cards on an app screen = fail. (d) State the reason for the division in one phrase taken from the content (tiers, a sequence, a comparison, one record and its parts); \"it is clean\", \"it works\" and \"everyone does it\" are no reasons. (e) Put another product's name on the screen: a layout that stays plausible with no change is generic."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A stock screen that opens with three equal cards (\"Items\", \"Low stock\", \"Orders\"), each an icon tile over a heading and two grey lines, above a second row of the same cards."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The same screen as the list of parts with the shortfalls first, and one panel for the selected part: two tiers, two columns, and no card that is not a thing one acts on. Or four \"Needs you\" cards, each with a count, a title and its progress meter."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (structural artifact)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗" [.text " the screen is a template: a centred headline over rows of equal icon-heading-text cards, and no reason from the content can be stated for its division `[derived]`."],
      .rung false 2 "2" [.text " — one template block carries the screen (a row of equal cards as its lead) and the rest follows the content `[derived]`."],
      .rung false 3 "3" [.text " — a grid of same-size cards holds items that are not peers (different kind or importance) ", .source "*(source: Refactoring UI p.78)*", .text " `[derived]`."],
      .rung false 4 "4" [.text " — no template block, but one grid of true peers stands where a list or a table would serve and no reason is given `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the division of the screen is stateable in one phrase taken from the content; zero grids of same-size cards over items that are not peers; no centred headline over equal cards on an app screen ", .source "*(source: Refactoring UI p.78; Designing Interfaces p.223)*", .text " `[derived]`."],
      .rung false 6 "6" [.text " — + every card on the screen is a thing one acts on (a clickable item, a form, a panel that opens: ", .ref .GEST_5, .text "); none stands where spacing and alignment would do `[derived]`."],
      .rung false 7 "7" [.text " — + regions differ in size by their importance: the widest zone is the one the screen's objective names (", .ref .LAY_1, .text ", ", .ref .LAY_10, .text ") ", .source "*(source: Designing Interfaces p.223)*", .text " `[derived]`."],
      .rung false 8 "8" [.text " — + the grid is broken on purpose in at most ONE element, and that break has a stated reason `[derived]`."],
      .rung false 9 "9" [.text " — + with another product's name on it the layout no longer fits: it cannot be reused unchanged `[derived]`."],
      .rung false 10 "10 — ✓" [.text " every division, size and container on the screen is traceable to a property of the content; nothing on it is there because a template had a slot for it `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " med (2) — derived principle with no direct expert weight line; seeded by ", .ref .LAY_10, .text " (high) and ", .ref .LAY_4, .text " (med)."] } ]
  gap := [""]
}

def LAY_12 : Rule := {
  id := .LAY_12
  title := "Nothing is cut by a hair"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A box or a picture near an edge or the fold stays clear of it, or is cut deep enough to read as a bleed."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; outside sources name it:"],
      lines := [
      .bullet [.text "taste-skill report, rows T036 to T038. Mechanism: an edge missed by a few pixels reads as a slip, while a deep cut reads as a choice."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") A picture in a frame keeps ", .val .layEdgeBleedMin 0 [.num 0, .sep "px"], .text " of ground, or is cut by ", .val .layEdgeBleedMin 0 [.num 0, .sep "px"], .text " or more; a thinner sliver = fail. (", .num .marker "2", .text ") At ", .val .layTabletViewports 0 [.num 0, .sep "×", .num 1], .text " and ", .val .layTabletViewports 1 [.num 0, .sep "×", .num 1], .text ", the first screen cuts no box by less than ", .val .layFoldCutMin 0 [.num 0, .sep "px"], .text ". (", .num .marker "3", .text ") A fade covers context only; the subject sits clear of the last ", .val .layFadeClearMin 0 [.num 0, .sep "px"], .text " of the fade."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A screenshot that overhangs its frame by 6px."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The screenshot 24px inside its frame, or cut by 80px."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a picture overhangs its frame by a sliver, or the first screen cuts a box by less than ", .val .layFoldCutMin 0 [.num 0, .sep "px"], .text " `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every framed picture keeps ", .val .layEdgeBleedMin 0 [.num 0, .sep "px"], .text " of ground or is cut by that much or more; the first screen cuts no box by less than ", .val .layFoldCutMin 0 [.num 0, .sep "px"], .text "; every fade covers context only `[derived]`."],
      .rung false 10 "10 — ✓" [.text " every edge and the fold read as chosen: each picture sits clearly inside its frame or clearly bleeds, and every subject stands clear of each fade `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived from outside sources (taste-skill); no book weight line."] } ]
  gap := [""]
}

def LAY_13 : Rule := {
  id := .LAY_13
  title := "Safe areas on phones"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Fixed bars, toasts and sheets on a phone stay clear of the notch, the home bar and the rounded corners."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; outside sources name it:"],
      lines := [
      .bullet [.text "impeccable, Emil Kowalski and Vercel reports, rows I137, R87 and V-G7. Mechanism: a control under the notch or the home bar cannot be read or reached."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " The viewport sets `viewport-fit=cover`, and each fixed element pads by `env(safe-area-inset-*)`. On a notched phone window, every control sits inside the safe area."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A bottom action bar under the home indicator."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The bar padded by the safe-area inset, its background still reaching the edge."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a control or a fixed bar sits under the notch, the home indicator or a rounded corner `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every fixed element pads by the safe-area inset, and every control sits inside the safe area on a notched window `[derived]`."],
      .rung false 10 "10 — ✓" [.text " every fixed bar, toast and sheet reads as drawn for the device: clear of the notch, the home bar and the corners, with its background still reaching the edge `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived from outside sources (impeccable, Emil Kowalski, Vercel); no book weight line."] } ]
  gap := [""]
}

def LAY_14 : Rule := {
  id := .LAY_14
  title := "Chips and badges keep their words"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A badge stays whole on one line, and the name beside it gives way. A set of chips wraps, or shows the first ones and a button with the number of the rest. No chip is cut and none runs out of its box."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Outside sources, no book:"],
      lines := [
      .bullet [.text "nextlevelbuilder/ui-ux-pro-max-skill (MIT): a set of chips wraps or hides its rest behind a button that works, and a badge is never cut."],
      .bullet [.text "emilkowalski/skills (MIT): a line with many tags shows a few and the number of the rest."],
      .bullet [.text "Mechanism: a badge is read as one sign. Half a badge is a wrong word."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Give one item twelve tags and the longest label that the product allows, in the narrowest column and at double text size. Each badge is whole, the name is cut before it (", .ref .TABLE_1, .text "), and the button with the number opens the rest by the keyboard too. A badge tells a state and does nothing; a chip is a value or an act and looks pressable (", .ref .AFFORD_2, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A line four rows high, full of tags, with the last one cut at the edge."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Three tags and \"", .num .example "+9", .text "\"."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a label is cut or runs out of its box `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every badge is whole and every set of chips wraps or counts its rest `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the tags shown first are the ones that the person filters by `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): it shows with real data only."] } ]
  gap := [""]
}

def LAY_15 : Rule := {
  id := .LAY_15
  title := "Orientation and tablets"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A layout does not lock to one orientation: in landscape it is rebuilt as panes side by side with repositioned controls, with nothing clipped or letterboxed, and a tablet gets two columns, side panels or master-detail. An orientation is fixed only when the task itself requires it, never to hide a layout defect."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; three outside sources state it (addyosmani/web-quality-skills, nextlevelbuilder/ui-ux-pro-max-skill, pbakaus/impeccable). `[derived]` Mechanism: a person holds the device the way it rests, in a stand or on a desk; a layout that works in one orientation only shuts that person out."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Turn the phone to landscape on each screen: all content stays readable and every control reachable, with nothing clipped or letterboxed. (b) On a tablet width the layout holds at least ", .val .layoutTabletColumns 0 [.num 0], .text " columns, a side panel or master-detail where a list leads to a detail. (c) Count the orientation locks that no task demands: target ", .val .layoutOrientationLocks 0 [.num 0], .text ". Not measured on graded screens: none of the graded screens was graded on a phone or a tablet in two orientations."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A phone app locked to portrait to hide a broken landscape; a tablet showing the phone layout stretched."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Landscape puts the list and the detail side by side; the tablet follows the orientation."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " content is clipped or unreadable in one orientation `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " both orientations stay readable and operable, and no orientation lock lacks a task `[derived]`."],
      .rung false 10 "10 — ✓" [.text " + landscape restructures into panes, and the tablet takes two columns or master-detail `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived from outside sources; a locked or broken orientation shuts out people who cannot turn the device."] } ]
  gap := [""]
}

def LAY_16 : Rule := {
  id := .LAY_16
  title := "The page header stands at the top of the page"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The page header, with the name of the place and its acts, stands at the top of the page, under the top bar."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a page header stands at the top on ", .num .source "343", .text " of ", .num .source "391", .text " (", .num .source "88%", .text ") of the page headers read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*", .text " Per job of the screen:"],
      lines := [
      .bullet [.text "overview ", .num .source "64", .text " of ", .num .source "64", .text "; table ", .num .source "37", .text " of ", .num .source "38", .text "; analysis ", .num .source "21", .text " of ", .num .source "21"]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the page header. It stands in the top third of the page. Count the page headers that stand lower: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " The name of the place set under the content."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The page header as the first band of the page."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the header stands lower than other content."],
      .rung false 5 "5 — THRESHOLD:" [.text " the header stands at the top of the page."],
      .rung false 10 "10 — ✓" [.text " + the main act stands at its right end."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def LAY_17 : Rule := {
  id := .LAY_17
  title := "The site footer stands at the foot of the page"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On a site, the footer is the last band, at the foot of the page."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a footer stands at the foot on ", .num .source "39", .text " of ", .num .source "42", .text " (", .num .source "93%", .text ") of the footers read. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the footer. Nothing of the page stands under it. Count the footers with content under them: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Links of the footer in the middle of the page."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The footer as the last band."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the footer stands above other content."],
      .rung false 5 "5 — THRESHOLD:" [.text " the footer is the last band."],
      .rung false 10 "10 — ✓" [.text " + it holds the legal and contact links."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def LAY_18 : Rule := {
  id := .LAY_18
  title := "The status strip: time at the left, icons at the right"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A status strip of a device or a system stands at the top of the screen. The time stands at its left end and the signs (signal, battery) at its right end."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a strip of system status stands at the top on ", .num .source "39", .text " of ", .num .source "39", .text " (", .num .source "100%", .text ") of those read and a strip of device status on ", .num .source "38", .text " of ", .num .source "38", .text " (", .num .source "100%", .text "); the time stands at the left on ", .num .source "37", .text " of ", .num .source "39", .text " (", .num .source "95%", .text ") and ", .num .source "32", .text " of ", .num .source "38", .text " (", .num .source "84%", .text "); the signs stand at the right on ", .num .source "38", .text " of ", .num .source "39", .text " (", .num .source "97%", .text ") and ", .num .source "37", .text " of ", .num .source "38", .text " (", .num .source "97%", .text "). ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the status strip. It touches the top edge. The time is its first piece and the signs are its last. Count the strips that differ: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A status strip with the time in the middle of a drawn phone and the signs at the left."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Time at the left, signs at the right, at the top edge."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the strip stands lower or reverses its sides."],
      .rung false 5 "5 — THRESHOLD:" [.text " the strip stands at the top, time left, signs right."],
      .rung false 10 "10 — ✓" [.text " + the strip never covers a control."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def LAY_19 : Rule := {
  id := .LAY_19
  title := "The toolbar of a list and detail screen stands at the top"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " On a screen of a list beside a detail, the toolbar stands at the top, above both."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Measured, not derived from a book: a toolbar stands at the top on ", .num .source "38", .text " of ", .num .source "41", .text " (", .num .source "93%", .text ") of the toolbars read on such screens. ", .source "*(source: the real screens read for this library, counted by kind of part and by job of the screen)*"] },
    { kind := .test, label := "Objective test.",
      head := [.text " Find the toolbar. It stands in the top third of the screen. Count the toolbars that stand lower: there should be none."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A toolbar set between the list and the detail."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A toolbar above the list and the detail."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " the toolbar stands lower than the list."],
      .rung false 5 "5 — THRESHOLD:" [.text " the toolbar stands at the top."],
      .rung false 10 "10 — ✓" [.text " + its tools act on the chosen item."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): measured on screens that mostly follow the habit; it states a common place, not a proven benefit."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "layout-balance-composition.md"
  blocks := [prose1, .rule LAY_1, .rule LAY_2, .rule LAY_3, .rule LAY_4, .rule LAY_5, .rule LAY_6, .rule LAY_7, .rule LAY_8, .rule LAY_9, .rule LAY_10, .rule LAY_11, .rule LAY_12, .rule LAY_13, .rule LAY_14, .rule LAY_15, .rule LAY_16, .rule LAY_17, .rule LAY_18, .rule LAY_19] }

end DesignRules.Lib.LayoutBalanceComposition
