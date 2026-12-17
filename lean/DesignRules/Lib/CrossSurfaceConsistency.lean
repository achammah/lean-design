import DesignRules.Basic

/-! The rule file `cross-surface-consistency.md` as source. -/

namespace DesignRules.Lib.CrossSurfaceConsistency
open DesignRules

def prose1 : Block := .prose [
  [.text "# Cross-Surface Consistency"],
  [],
  [.text "Pillar 4 in full: every element fits the app it lands in — same rule-set, same behavior, same vocabulary — while staying crafted. Two layers: internal system consistency (the screen obeys its own small rule-set) and sibling consistency (the screen matches the rest of the app)."],
  [],
  [.text "---"],
  []
]

def XCON_1 : Rule := {
  id := .XCON_1
  title := "Same role, same treatment — everywhere"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Elements with one semantic role (primary buttons, card headers, severity chips, selection states, the same OBJECT class on different canvases/media) look and behave identically across every surface; visual difference is correctly read as meaning difference."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Universal Principles* (p.56). Mechanism: sameness lets learning transfer, so attention frees for the task instead of re-decoding each surface; the book names four kinds — aesthetic, functional, internal, external."],
      .bullet [.text "*Designing Interfaces* (p.218). Mechanism: shared styling is a functional claim — a different treatment tells users (correctly or not) that the thing behaves differently."],
      .bullet [.text "*About Face* (Ch17, p.431): the design-language argument — ad hoc per-screen choices, even individually fine, never accumulate into a coherent product."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Build a role×surface matrix: for each recurring role/object class, list every rendering and interaction model across screens and media. All members of a class share the same {color, shape, corner-radius, size, position-in-group, interaction model} tuple; any role with ", .val .xconTreatmentsPerRole 0 [.sep ">", .num 0], .text " treatment absent a documented state reason (disabled/hover/selected) = defect. The same object class behaving differently on two sibling surfaces is the highest-severity form. Count deviations — ", .val .xconDeviationCount 0 [.num 0], .text " = internally consistent."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Delete is a red trash icon top-right on one screen, a grey \"X\" text link bottom-of-card on another; annotations on one canvas open popovers on click while the sibling canvas uses differently-styled inline panels for the same annotation objects."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One destructive treatment, one confirm pattern, one position rule product-wide; one annotation grammar identical on every canvas the object appears on; a genuinely different role (destructive delete vs primary confirm) gets its own deliberately distinct, consistent treatment."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-15 (Universal Principles p.57 — identical logo/color/typeface across locations); Designing Interfaces Fig. 4-13 (p.219)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a recurring pattern (delete action, status badge, primary button, same object class on different canvases) has a different color/icon/position per screen with no functional justification ", .source "*(source: Universal Principles — Consistency p.56; Designing Interfaces — Gestalt Similarity Fig.4-13 p.218)*", .text "."],
      .rung true 2 "2" [.text " — consistent within one section but breaks in ", .num .rung "1-2", .text " other areas of the product — a partial audit fail ", .source "*(Universal Principles — Consistency p.56)*", .text "."],
      .rung true 3 "3" [.text " — same-role controls mostly consistent but one unexplained outlier exists in a class of ", .num .rung "≥4", .text " same-role controls ", .source "*(Designing Interfaces — Gestalt Similarity p.218)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " zero unjustified deviations found in a full instance audit of a given recurring pattern (same icon/color/position/wording everywhere it appears); every member of a same-action-class shares the {color, shape, corner-radius, size} tuple, any outlier a documented state (disabled/hover/selected) ", .source "*(Universal Principles — Consistency p.56; Designing Interfaces — Gestalt Similarity p.218)*", .text "."],
      .rung true 6 "6" [.text " — threshold met AND the same object class behaves identically (interaction model, not just look) on every sibling surface/canvas it appears on *[derived — extends the visual-match test both books define to the behavioral dimension the principle's own Rule names]*."],
      .rung true 7 "7" [.text " — threshold met across MULTIPLE recurring role classes (", .num .rung "≥3", .text "), not just one spot-checked pattern, including internal consistency across the design system's own building blocks ", .source "*(Universal Principles — Consistency p.56)*", .text "."],
      .rung true 8 "8" [.text " — + recurring actions (delete, confirm, close) hold the same position-in-group on every surface, zero deviations ", .source "*(Universal Principles — Consistency \"position\" dimension p.56)*", .text "."],
      .rung true 9 "9" [.text " — + genuinely distinct roles (destructive vs primary) each carry their OWN consistent, deliberately distinct treatment, used to signal the difference ", .source "*(Designing Interfaces — Fig.4-13 \"distinguishing one item via a deliberate accent\" p.219)*", .text "."],
      .rung true 10 "10" [.text " — all four kinds — aesthetic, functional, internal, external — verified consistent, including alignment with platform/external convention where relevant ", .source "*(Universal Principles — Consistency p.56-57, the Bob Evans franchise-identity standard)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Universal Principles: high; Designing Interfaces (Gestalt Similarity): high."] } ]
  gap := [""]
}

def XCON_2 : Rule := {
  id := .XCON_2
  title := "A design language: few recurring visual words"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A deliberate vocabulary — a corner radius, an accent, a card treatment, a type scale, a copy tone — recurs across screens and accumulates into a recognizable product feel; per-screen invention never adds up."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face* (Ch17, p.431). Mechanism: recognition and brand association come from composition of a small vocabulary, not from any single good screen."],
      .bullet [.text "*Refactoring UI* (p.20, p.25): typeface voice, color, border radius, copy tone are chosen once; on radius specifically: pick one corner style for the whole interface; square mixed with rounded looks worse than either alone. Mechanism: each axis telegraphs personality; independently-decided components send contradictory signals."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " A reviewer unfamiliar with the internal system names the product's ", .val .xconVisualWords 0 [.num 0, .sep "–", .num 1], .text " recurring visual words (radius, accent, card treatment, type scale, tone) after seeing ", .val .xconScreensShown 0 [.num 0], .text " unrelated screens — and can predict a ", .val .xconPredictedScreen 0 [.num 0], .text "th screen's styling from them. Failure to name a consistent set = language missing. Secondary check: exactly one radius convention (square OR rounded) across the interface; mixed conventions = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Screen A: 4px-radius flat cards; screen B: 16px-radius shadowed cards; screen C: square outlined cards — three personalities, no product."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One radius scale (a box in a box follows ", .ref .SPACE_3, .text "), one elevation token, one accent for primary actions, one copy register — screen D's styling is guessable sight-unseen."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-32 (Refactoring UI pp.20–26 personality axes)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — ", .val .xconScreensShown 0 [.num 0], .text " unrelated screens each invent their own vocabulary (corner radius, card treatment) with zero overlap ", .source "*(source: About Face — design language Ch.17 p.431)*", .text "."],
      .rung true 2 "2" [.text " — only ", .num .rung "1", .text " of ", .val .xconVisualWords 0 [.num 0, .sep "–", .num 1], .text " vocabulary elements (radius, accent, card style, type scale, copy tone) is shared across screens; the rest vary ", .source "*(About Face p.431)*", .text "."],
      .rung true 3 "3" [.text " — ", .num .rung "2", .text " of ", .num .rung "4", .text " personality axes (typeface/color/radius/tone) are internally consistent, ", .num .rung "2", .text " are not ", .source "*(Refactoring UI — Coherent personality pp.313-320)*", .text "."],
      .rung true 4 "4" [.text " — ", .num .rung "3", .text " of ", .num .rung "4", .text " axes internally consistent, one still drifting (commonly copy tone, least visually obvious) ", .source "*(Refactoring UI p.316)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " a reviewer unfamiliar with the system, shown ", .val .xconScreensShown 0 [.num 0], .text " unrelated screens, names a consistent set of ", .val .xconVisualWords 0 [.num 0, .sep "–", .num 1], .text " recurring visual words ", .source "*(About Face p.431 — the book's stated test)*", .text "."],
      .rung true 6 "6" [.text " — exactly one radius convention (square OR rounded) across the interface ", .source "*(Refactoring UI p.20)*", .text "."],
      .rung true 7 "7" [.text " — all ", .val .xconVisualWords 0 [.num 0, .sep "–", .num 1], .text " named words are consistent AND consistently applied across every screen sampled (not just the ", .val .xconScreensShown 0 [.num 0], .text " tested), no screen the odd one out ", .source "*(About Face p.431)*", .text "."],
      .rung true 8 "8" [.text " — all four personality axes internally consistent across the product, and the chosen direction plausibly matches the stated brand goal ", .source "*(Refactoring UI pp.313-320)*", .text "."],
      .rung true 9 "9" [.text " — the reviewer correctly PREDICTS a ", .val .xconPredictedScreen 0 [.num 0], .text "th, unseen screen's styling in advance from the named words ", .source "*(About Face p.431 — the ✓ prediction standard)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ state fully: one radius scale everywhere, one consistent copy register, color and typeface both deliberately chosen and consistently applied, reinforcing a single coherent personality end to end ", .source "*(Refactoring UI pp.20-26, 313-320; About Face p.431)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI: medium; About Face: med-high (leans high at whole-product scale — noted, majority med for a per-surface review)."] } ]
  gap := [""]
}

def XCON_3 : Rule := {
  id := .XCON_3
  title := "Small-rule-set repetition is the designed-vs-assembled tell"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " \"Designed\" shows as repetition of a constrained set (spacing increments, palette, radii, type steps) across the WHOLE surface; one beautiful component beside a default-styled one reads assembled even when each passes alone. A component keeps few variants: ", .val .xconComponentVariantsMax 0 [.sep "at most ", .num 0], .text ", and a further variant needs a job no other variant does."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Designing Interfaces* (pp.216–217). Its spacing-audit framing (Ch.5 argument, p.493 area): values clustering on a repeated scale = designed; scattered ad hoc = assembled regardless of individual component quality — the mechanism for \"designed vs assembled\" is repetition of a constrained visual system, not any single nice element."],
      .bullet [.text "*About Face* (Ch17, p.423). Mechanism: near-identical-but-not-identical values read as unintentional sloppiness even when each instance looks acceptable alone."],
      .bullet [.text "*Refactoring UI* (pp.70–74, also 28–32), p.71; rule of thumb, p.72. Mechanism: pre-defined scales exist precisely to force this repetition and kill imperceptible distinctions."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Sample ", .val .xconSampleValues 0 [.sep "≥", .num 0], .text " padding/margin values, all radii, all type sizes, all colors per screen: each clusters on the defined scale (e.g. ", .num .example "4/8/16/24px", .text "); ad-hoc values (", .num .example "11/17/9px", .text "), adjacent scale steps differing by ", .val .xconStepDiffUnder 0 [.sep "<", .num 0, .sep "%"], .text " (type sizes are judged as ", .ref .TYPE_1, .text " judges them `[derived]`: the step is measured between the sizes in use on the surface, a defined type scale may hold closer steps at its small end, and an app screen takes ", .val .typoStepMinApp 0 [.num 0, .sep "%"], .text " with its one defined close pair), near-duplicate colors doing one job, or browser-default controls beside styled ones = assembled. The rungs below read \"the ", .val .xconStepDiffUnder 0 [.num 0, .sep "%"], .text " threshold\" with this reading. Count the variants of each component across the pages of the product: more than ", .val .xconComponentVariantsMax 0 [.num 0], .text " with overlapping looks = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A custom toggle beside an unstyled default dropdown with improvised 11px/17px padding between them — each element acceptable, the surface a patchwork. Twelve button variants, several of them near twins."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Every control on the same spacing scale, radius, and palette — one deliberate system; the toggle and dropdown are visibly siblings. Four button variants: primary, secondary, link and danger."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-06 (Fig. 4-8 gridless vs gridded, pp.216–217), RU-03 (pp.70–74 spacing-scale bar chart)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — major block edges scattered across many one-off x-coordinates (", .num .rung "12/18/15/22px", .text " picked by eye), no discernible grid; adjacent scale values differ by ", .num .rung "<10%", .text " with no relationship between them ", .source "*(source: Designing Interfaces — grid pp.216-217/52-59; Refactoring UI — non-linear scales pp.70-74/79-85)*", .text "."],
      .rung true 2 "2" [.text " — a grid loosely followed for some elements but broken by ", .num .rung "≥30%", .text " of blocks; some scale steps meet the ", .val .xconStepDiffUnder 0 [.num 0, .sep "%"], .text " threshold, others (especially at the small end) don't ", .source "*(Designing Interfaces pp.216-217; Refactoring UI p.72 \"no two values... closer than about 25%\")*", .text "."],
      .rung true 3 "3" [.text " — a near-duplicate value serving one functional role exists (two non-identical values within ", .num .rung "20%", .text " doing the same job) ", .source "*(About Face p.423)*", .text "."],
      .rung true 4 "4" [.text " — a browser-default control renders beside a custom-styled one, but only in a secondary/low-traffic region *[derived — the principle's own ✗ patchwork case, scoped to severity by traffic]*."],
      .rung true 5 "5 — THRESHOLD:" [.text " distinct major-block edge x-values on the page ", .val .xconBlockEdges 0 [.sep "≤", .num 0, .sep "–", .num 1], .text " (a real grid system in use); every adjacent spacing/type-scale step ", .val .xconStepDiffUnder 0 [.sep "≥~", .num 0, .sep "%"], .text " apart (type sizes as the test reads them: ", .ref .TYPE_1, .text " `[derived]`) ", .source "*(Designing Interfaces pp.216-217; Refactoring UI p.72)*", .text "."],
      .rung true 6 "6" [.text " — both the radius set and the type-size set are each closed (every observed value is a member of one defined scale) ", .source "*(Refactoring UI p.20/pp.313-320 — one radius convention; #9 scale-membership mechanism)*", .text "."],
      .rung true 7 "7" [.text " — margins and gutters are visually distinct and consistently sized (e.g. one ", .num .example "8px", .text "-unit scale) across all page regions; the scale is deliberate and sufficiently dense (", .num .rung "~10+", .text " steps) ", .source "*(Designing Interfaces pp.216-217; Refactoring UI p.72 \"a deliberate, sufficiently-dense scale\")*", .text "."],
      .rung true 8 "8" [.text " — zero near-duplicate values for one job anywhere on the surface ", .source "*(About Face p.423 — \"make that spacing exactly the same\")*", .text "."],
      .rung true 9 "9" [.text " — no default/styled patchwork anywhere, even in secondary regions; grid holds across MULTIPLE pages in the product, not just one screen ", .source "*(Designing Interfaces pp.216-217 — cross-page harmony)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ examples fully: one deliberate spacing/radius/palette system with zero one-off values, verified across ", .num .rung "≥2", .text " pages ", .source "*(Refactoring UI pp.70-74; Designing Interfaces pp.216-219)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Designing Interfaces (grid; spacing-audit): high; Refactoring UI (scales): high; About Face (unnecessary variation): med — majority high, AF dissent noted."] } ]
  gap := [""]
}

def XCON_4 : Rule := {
  id := .XCON_4
  title := "Consistency without rigidity; diverge in the spirit"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Obey standards and the product's own idioms unless a truly superior alternative exists; when diverging, honor the spirit of the pattern — and when clarity and consistency genuinely conflict, clarity wins, stated as an explicit tradeoff."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face* (Ch17, pp.430–431).; \"Consistency doesn't imply rigidity.\" The book's own case: PowerPoint forced into Word/Excel's menu structure gains little and loses ease of use, because the structure is alien to what users expect — yet PowerPoint rightly keeps its unique slide-sorter. Mechanism: blind conformity produces awkward interfaces; un-anchored novelty breaks learned expectations — the fix is judged divergence with a stated reason."],
      .bullet [.text "*Don't Make Me Think* (p.56). Mechanism: consistency is valuable but subordinate — it exists to serve comprehension, not to override it."],
      .bullet [.text "*Universal Principles* (p.56, note 1): quotes Emerson's line on foolish consistency in the margin — the book's own caveat against consistency for its own sake."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Every divergence from platform convention or the product's own established pattern carries a one-line written rationale naming the concrete advantage; divergences with none on file = fail. Clarity-vs-consistency conflicts resolve via an explicit stated \"clarity gain X / consistency cost Y\" — never silently defaulted to \"match the system\" or \"break the system\"."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A one-off left-aligned checkbox where every sibling screen uses right-aligned toggles, no reason on file; a destructive \"Delete all\" button forced system-grey \"for consistency\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The established toggle everywhere, or a documented \"toggle can't express Off/Auto/On → dropdown\"; \"Delete all\" deliberately rendered red — a stated clarity-over-consistency call about risk."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a control diverges from platform or the product's own established pattern for the same job with zero documented rationale; AND a clarity-critical signal (destructive action) is forced into system-wide consistency with no acknowledgment of the cost ", .source "*(source: About Face — Consistency Ch.17 p.430-431; Don't Make Me Think — Clarity trumps consistency p.56, p.81-89)*", .text "."],
      .rung true 2 "2" [.text " — a divergence exists with a rationale, but it doesn't cite a genuine functional advantage (just preference/deadline) ", .source "*(About Face p.430-431)*", .text "."],
      .rung true 3 "3" [.text " — a clarity-vs-consistency conflict wasn't noticed/considered at all — outcome may accidentally be fine, but no reasoning trail exists ", .source "*(Don't Make Me Think p.56)*", .text "."],
      .rung true 4 "4" [.text " — the conflict is noticed and a choice is made, but the tradeoff isn't stated/documented anywhere ", .source "*(Don't Make Me Think p.56)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " every divergence from convention has a written one-line rationale citing a specific advantage ", .source "*(About Face p.430-431 — the book's own bar)*", .text "."],
      .rung true 6 "6" [.text " — the tradeoff is stated and the choice reasonably favors clarity where it matters, with only minor unexplained residue elsewhere ", .source "*(Don't Make Me Think p.56)*", .text "."],
      .rung true 7 "7" [.text " — no unjustified divergences AND at least one divergence is a clear case of \"truly superior alternative\" correctly applied ", .source "*(About Face p.431 — dropdown replacing a toggle that can't express tri-state)*", .text "."],
      .rung true 8 "8" [.text " — every destructive/high-risk action keeps a visually distinctive treatment even against system uniformity *[derived — converges Don't Make Me Think's \"Delete all\" case with About Face's \"obey standards unless truly superior\" caveat]*."],
      .rung true 9 "9" [.text " — consistent with established convention everywhere it should be, with occasional, well-reasoned, clearly-labeled departures that don't fight the user's mental model ", .source "*(About Face p.431 — PowerPoint's slide-sorter case)*", .text "."],
      .rung true 10 "10" [.text " — every clarity-vs-consistency conflict is explicitly reasoned and resolved in clarity's favor where it counts, zero silent defaults either way ", .source "*(Don't Make Me Think p.56 — the red \"Delete all\" ✓ case)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — About Face: med; Don't Make Me Think (clarity trumps consistency): med."] } ]
  gap := [""]
}

def XCON_5 : Rule := {
  id := .XCON_5
  title := "Almost-consistent is worse than clearly different (uncanny valley)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A component ALMOST matching the system — near-radius, near-color, familiar-but-tweaked — reads as more wrong than a clearly distinct one; fix by full consistency or deliberate, obvious difference, never \"almost\"."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Universal Principles* (p.242). Contributing conditions listed directly: odd facial proportions, asymmetry, unusual eye movement and unnatural skin each trigger the uncanny valley. Mechanism (via the book's own consistency cross-link): small deviations in proportion or subtle properties are sufficient triggers — so a partially-applied design system is not \"a little off\", it reads BROKEN, more wrong than an obviously different treatment; the two stable states are identical or clearly distinct."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Token-diff a new component against the system across every axis — spacing, color tokens, radius, type scale, motion curves: the result must be ", .val .xconTokenMatch 0 [.num 0, .sep "%"], .text " match, or a deliberately distinct, documented, visibly different treatment. ", .val .xconNearMiss 0 [.num 0, .sep "–", .num 1], .text " near-miss properties (e.g. matched colors but a subtly different radius) = the uncanny zone, fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " New feature buttons use the exact system colors and spacing but a subtly different radius and shadow — users can't say what's wrong, only that it feels broken."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Radius and shadow matched exactly to the system tokens; or the feature visibly restyled as a distinct, labeled treatment nobody mistakes for the standard one."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-12 (Universal Principles p.242 uncanny-valley curve)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a component claims to match an existing design system but deviates on ", .val .xconNearMiss 0 [.num 0, .sep "-", .num 1], .text " properties (corner-radius, shadow) while matching everything else — reads as \"broken,\" not intentional ", .source "*(source: Universal Principles — Uncanny Valley p.242)*", .text "."],
      .rung true 2 "2" [.text " — the deviation is reduced to a single subtle property but still triggers an \"almost right\" perception on close inspection ", .source "*(Universal Principles p.242)*", .text "."],
      .rung true 3 "3" [.text " — only a partial/spot-check audit exists, not a full token diff across all six axes *[derived — from the principle's own Measure: \"audit every token... count partial/near-match deviations\"]*."],
      .rung true 4 "4" [.text " — a deliberately distinct component exists but is visibly different yet undocumented/unlabeled *[derived — from the principle's own ✓ case requiring a \"clearly-marked\" distinct treatment]*."],
      .rung true 5 "5 — THRESHOLD:" [.text " the component is either ", .val .xconTokenMatch 0 [.num 0, .sep "%"], .text " consistent with the system's tokens (spacing/color/type/motion) OR deliberately, visibly styled as a distinct treatment (e.g. clearly-marked beta) — never \"almost the same\" ", .source "*(Universal Principles p.242)*", .text "."],
      .rung true 6 "6" [.text " — a full side-by-side token audit is performed across ALL six axes {spacing, color, radius, type, shadow, motion}, not spot-checked ", .source "*(Universal Principles p.242 — the book's own Measure)*", .text "."],
      .rung true 7 "7" [.text " — threshold met and verified via that full audit, with recorded values per component on every axis ", .source "*(Universal Principles p.242)*", .text "."],
      .rung true 8 "8" [.text " — any deliberately distinct component differs on ", .num .rung "≥2", .text " axes at a clearly visible magnitude AND is documented/labeled as distinct ", .source "*(Universal Principles p.242 — mechanism of the ✓ case)*", .text "."],
      .rung true 9 "9" [.text " — zero \"almost right\" components found across a full audit of the surface ", .source "*(Universal Principles p.242)*", .text "."],
      .rung true 10 "10" [.text " — matches the book's own standard exactly: full consistency or an unmistakably distinct, intentional treatment, with zero \"almost right\" components found anywhere on the audited surface ", .source "*(Universal Principles p.242)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Universal Principles: med."] } ]
  gap := [""]
}

def XCON_6 : Rule := {
  id := .XCON_6
  title := "Interaction continuity: name-match and landing contracts"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " What you click matches where you land (link label ≈ destination heading); deep entries (notification, search, shared link) land on the specific target, never a generic top screen. Consistency includes behavior across time, not just style across space. One action keeps one wording wherever it appears, and one destination keeps one label. The address holds the state of the view (", .ref .NAV_6, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Don't Make Me Think* (p.106). Mechanism: each mismatch is a micro-doubt tax that compounds into distrust."],
      .bullet [.text "*Don't Make Me Think* (p.185). Mechanism: a generic landing converts a completed navigation into a fresh search the user never asked for."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Click-test every primary nav/CTA label against the destination H", .num .marker "1", .text "/page title using string similarity: flag any pair with ", .val .xconLabelOverlapFlag 0 [.sep "<", .num 0, .sep "%"], .text " token overlap that lacks an obviously-equivalent phrasing (Krug's own tolerated case: \"Gifts for Him\" → \"Gifts for Men\"). Separately, verify every external entry point (email link, push notification, shared URL, search-result link) resolves to the specific referenced content; any landing on Home/a generic feed instead = fail, zero tolerance. Group the links of the product by their target: each group carries one label string. On a showcase page, the main action keeps one wording. Its label stands only in the header, the hero, the closing band and the phone action bar. `[derived]` Set a filter, then copy the address into a new tab, reload and go Back: each returns the same view (", .ref .NAV_6, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Nav \"Pricing\" → H1 \"Plans & Packages\" with no echo of \"Pricing\" above the fold; a \"Your order has shipped\" notification opening the generic home feed, leaving the user to find the order. \"Get started\", \"Start free\" and \"Try it\" all lead to the one sign-up."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Pricing\" → \"Pricing\"; the notification opens that order's tracking detail screen directly. \"Start free\" is the one label of the sign-up, wherever it appears."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (prose-only, pp.106/185)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — a nav label and its destination's H", .num .marker "1", .text " share no discernible relationship, with no visual echo anywhere above the fold; AND/OR an entry point lands on a generic home/feed, forcing the user to re-navigate manually ", .source "*(source: Don't Make Me Think — name-match p.106, deep-link integrity p.185)*", .text "."],
      .rung true 2 "2" [.text " — token overlap is ", .val .xconLabelOverlapFlag 0 [.sep "<", .num 0, .sep "%"], .text " and the mismatch is not an obviously-equivalent reworking ", .source "*(Don't Make Me Think p.106)*", .text "."],
      .rung true 3 "3" [.text " — an entry point lands closer to the target (the right section) but not the specific item, still requiring extra navigation ", .source "*(Don't Make Me Think p.185)*", .text "."],
      .rung true 4 "4" [.text " — token overlap is borderline (", .num .rung "~60–70%", .text ") or the relationship is inferable but requires a beat of thought ", .source "*(Don't Make Me Think p.106)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " token overlap ", .val .xconLabelOverlapMin 0 [.sep "≥", .num 0, .sep "%"], .text " (an accepted equivalent phrasing counts — \"Gifts for Him\" → \"Gifts for Men\"); an entry point lands on the correct content though it may drop context (right order, wrong tab) ", .source "*(Don't Make Me Think p.106, p.185)*", .text "."],
      .rung true 6 "6" [.text " — wherever label and H", .num .marker "1", .text " differ, the clicked word appears somewhere above the fold on the destination ", .source "*(Don't Make Me Think p.106 — \"implicit social contract\")*", .text "."],
      .rung true 7 "7" [.text " — every deep entry point lands on the exact referenced content with only cosmetic loss of context ", .source "*(Don't Make Me Think p.185)*", .text "."],
      .rung true 8 "8" [.text " — the same label leads to the same destination everywhere it appears, and one destination carries one label, zero exceptions *[derived — the name-match contract applied product-wide per Don't Make Me Think p.", .num .source "106", .text "]*."],
      .rung true 9 "9" [.text " — label and destination H", .num .marker "1", .text " match exactly or near-exactly with zero ambiguity across the primary nav ", .source "*(Don't Make Me Think p.106 — the ✓ \"Pricing\"→\"Pricing\" case)*", .text "."],
      .rung true 10 "10" [.text " — every external entry point (email link, push notification, shared URL, search result) lands precisely on the referenced content in full context, zero extra navigation required, anywhere on the product ", .source "*(Don't Make Me Think p.185 — \"Zero tolerance\")*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Don't Make Me Think: deep-link integrity high (\"zero tolerance\"), name-match med — split within the source noted; the zero-tolerance half carries the majority of the principle's points, so high."] } ]
  gap := [""]
}

def XCON_7 : Rule := {
  id := .XCON_7
  title := "Persistent chrome is a stability promise"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Global navigation (site ID, sections, ", .val .xconUtilityItems 0 [.sep "≤", .num 0], .text " utilities, search) appears in the same place, style, and item set on every screen (focused task flows — checkout, registration — excepted). Help, contact and chat stand in the same order on every page that shows them (addyosmani/web-quality-skills, MIT)."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Don't Make Me Think* (p.97, p.101): Site ID, Sections, Utilities, Search — with the constraint: the persistent navigation fits only four or five utilities, the ones needed most; more get lost in the crowd. Mechanism: navigation that stays put on every page is what lets users stop re-orienting; crowding utilities destroys the very findability the chrome exists to provide."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Diff the nav's item set, position, and styling across ", .val .xconPagesSampled 0 [.sep "≥", .num 0], .text " representative pages (excluding declared checkout/registration exceptions): zero unexplained differences allowed; count of persistent utility items ", .val .xconUtilityItems 0 [.sep "≤", .num 0], .text "."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 8 utilities on the home page, 5 different ones on the product page, the logo migrating from left to center between sections."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Identical nav — same items, same positions, same styling — on every non-checkout page; ≤5 utilities, the rest tucked behind an account/More entry."] },
    { kind := .crop, label := "Crop.",
      head := [.text " KR-04 (Ch.6 persistent-navigation anatomy diagram, \"XYZ Corp.\" Site ID / Utilities / Sections / Subsections, p.97 area)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — nav item set, position, or styling changes substantially across pages with no declared exception (logo migrating, item count/set differing) ", .source "*(source: Don't Make Me Think p.97, p.101)*", .text "."],
      .rung true 2 "2" [.text " — nav is mostly stable but ", .num .rung "≥2", .text " unexplained differences exist across a ", .val .xconPagesSampled 0 [.num 0], .text "-page sample ", .source "*(Don't Make Me Think p.97, p.101)*", .text "."],
      .rung true 3 "3" [.text " — more than ", .val .xconUtilityItems 0 [.num 0], .text " persistent utility items crowd the chrome ", .source "*(Don't Make Me Think p.101)*", .text "."],
      .rung true 4 "4" [.text " — nav stable in position and core sections, but ", .num .rung "1", .text " unexplained utility-item or styling difference remains ", .source "*(Don't Make Me Think p.97, p.101)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " utility items ", .val .xconUtilityItems 0 [.sep "≤", .num 0], .text "; nav stable in position and core sections across the sample ", .source "*(Don't Make Me Think p.101)*", .text "."],
      .rung true 6 "6" [.text " — all four required elements — Site ID, Sections, Utilities, Search — present in the chrome on every sampled page ", .source "*(Don't Make Me Think p.97 — persistent-navigation anatomy)*", .text "."],
      .rung true 7 "7" [.text " — nav identical across all sampled pages except declared exceptions (checkout/registration), utility count ", .val .xconUtilityItems 0 [.sep "≤", .num 0], .text " ", .source "*(Don't Make Me Think p.97, p.101)*", .text "."],
      .rung true 8 "8" [.text " — chrome is dropped only on declared focused flows, which still retain the Site ID *[derived — from the principle's own exception framing]*."],
      .rung true 9 "9" [.text " — zero unexplained differences across any sampled page, utility items clearly the most-needed ones ", .source "*(Don't Make Me Think p.97, p.101)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ case exactly: identical nav — same items, positions, styling — on every non-checkout page, ", .val .xconUtilityItems 0 [.sep "≤", .num 0], .text " utilities, the rest tucked behind an account/More entry ", .source "*(Don't Make Me Think p.97, p.101)*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Don't Make Me Think: high (page-diff measurable, high blast radius)."] } ]
  gap := [""]
}

def XCON_8 : Rule := {
  id := .XCON_8
  title := "Depth doesn't decay; output stays conservative"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The visual system, spacing, and indicator logic established at nav level ", .num .marker "1", .text " persists into levels ", .num .marker "2–3", .text "+ (where systems usually go ad hoc); and the product's own OUTPUT (formats, ordering, phrasing, layout) stays reliable and consistent while INPUT tolerance stays liberal. The same holds for every deeper surface `[derived]`: a side panel, a drawer, a detail view, a modal or a settings page is drawn with the care of the main page, in the same type scale, spacing, states and finish, with real content."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*Don't Make Me Think* (p.104). Krug's cited reasons: designers run out of time on levels 1–2 and stakeholders under-invest — yet users spend as much time on lower-level pages as at the top. Mechanism: effort is allocated by org attention, but user exposure is flat across depth — so decay at depth hits users exactly as often as the polished top."],
      .bullet [.text "*Laws of UX* (Postel, p.53–54). Mechanism: the conservative half is an output-consistency mandate — the system's own emissions (formats, orderings, generated layouts) must be dependable precisely so that variability can be absorbed on the input side."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Compare spacing unit, indicator style, and grouping logic at nav level ", .num .marker "1", .text " vs the deepest level: same tokens; any one-off pattern appearing only at depth = fail. Product outputs (dates, currency, orderings, generated layouts) byte-consistent across every surface that emits them — diff exported/rendered values across screens; ", .val .xconFormatsPerDatum 0 [.sep ">", .num 0], .text " format for the same datum = fail. `[derived]` Open the deepest surfaces a task reaches (a side panel, a drawer, a detail view, a modal, a settings page): each uses the tokens of the main page and shows its states with real content; a deeper surface that looks default-styled or unfinished beside the main page = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Level-1 tabs with a clean active underline; level-3 an unstyled bullet list with no active state; export dates formatted three ways (\"2026-07-24\", \"Jul 24\", \"24/07/26\") across three screens; a polished dashboard whose row panel is a grey box of default-styled fields."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Level-3 reuses the level-1 treatment one indent deeper — same tokens, same active-state grammar; one date format everywhere the product emits one; the row panel carries the same type, spacing, states and finish as the dashboard it opens from."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung true 0 "0" [.text " — the deepest level abandons the level-", .num .marker "1", .text " system entirely (unstyled bullet list, no active-state indicator at all); AND/OR product outputs (dates, currency, orderings) render in ", .num .rung "≥3", .text " different formats across the surfaces that emit them ", .source "*(source: Don't Make Me Think — multi-level nav p.104; Laws of UX — Postel's Law p.53-54 \"be conservative in what you do\" [derived] extended to output-format consistency)*", .text "."],
      .rung true 2 "2" [.text " — the deepest level uses some structure but a materially different visual language (different spacing unit, no active-state at all) ", .source "*(Don't Make Me Think p.104)*", .text "."],
      .rung true 3 "3" [.text " — exactly one emitted datum has two competing formats across surfaces *[derived — Postel's output-conservatism mechanism, p.", .num .source "53-54", .text "]*."],
      .rung true 4 "4" [.text " — the deepest level has an active-state indicator and consistent spacing, but introduces ", .num .rung "≥1", .text " one-off pattern not used at level ", .num .marker "1", .text " ", .source "*(Don't Make Me Think p.104)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " the deepest level matches level-", .num .marker "1", .text " tokens closely, with only minor cosmetic drift; exactly one format per emitted datum, product-wide ", .source "*(Don't Make Me Think p.104; [derived] Postel's Law p.53-54)*", .text "."],
      .rung true 6 "6" [.text " — the same active-state indicator grammar is present at every level, on the same channels as level ", .num .marker "1", .text " ", .source "*(Don't Make Me Think p.104 — \"same underline/bold treatment, one indent deeper\")*", .text "."],
      .rung true 7 "7" [.text " — exports/generated layouts diffed across emitting surfaces show the same structure with only minor styling drift *[derived — Postel's conservative-output mechanism applied to generated artifacts]*."],
      .rung true 8 "8" [.text " — the deepest level uses identical design tokens (spacing, indicator style, grouping logic) as level ", .num .marker "1", .text ", just nested deeper ", .source "*(Don't Make Me Think p.104 — the book's own ✓ standard)*", .text "; every deeper surface (panel, drawer, detail view, modal, settings page) is drawn with the tokens and the finish of the main page ", .source "*([derived])*", .text "."],
      .rung true 9 "9" [.text " — exports/generated layouts are byte/structure-identical across all emitting surfaces *[derived — strict form of Postel's conservative-output mandate, p.", .num .source "53-54", .text "]*."],
      .rung true 10 "10" [.text " — matches the ✓ case fully: level-", .num .marker "3", .text " reuses the level-", .num .marker "1", .text " treatment one indent deeper with zero one-off patterns, and one format holds everywhere the product emits a given datum, verified across every level and every emitting surface ", .source "*(Don't Make Me Think p.104; Laws of UX p.53-54 [derived])*", .text "."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Don't Make Me Think (multi-level rigor): med; Laws of UX (Postel): high, but its high rating is grounded chiefly in the input/forms half, which lives in ", .ref .FORM_1, .text "/3 — majority med for the output/depth half here, split noted."] } ]
  gap := [""]
}

def XCON_9 : Rule := {
  id := .XCON_9
  title := "New-surface intake rule [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Any NEW element/surface starts from the app's existing vocabulary — read the sibling screens first, reuse their tokens/components/behaviors, then craft within that envelope. \"Crafted\" and \"native\" are simultaneous: an improvement ignoring the household style is a pillar-", .num .marker "4", .text " regression even when beautiful in isolation; and an improvement applied to one surface without its siblings creates the divergence ", .ref .XCON_1, .text " forbids."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "*About Face* (Ch17, pp.430–431).; \"Consistency doesn't imply rigidity\" — the internal standard is the default envelope, divergence only in spirit and with a reason."],
      .bullet [.text "*Designing Interfaces* (pp.216–218): grid + similarity — \"the layout will have visual consistency and balance\"; same-type things get \"an identical (and distinctive) graphic treatment\" — the repeated small rule-set IS what a new surface must be assembled from."],
      .bullet [.text "*Universal Principles* (p.242): forms \"very close but not identical\" to the familiar turn \"distinctly unappealing\" — partial adoption of the house style lands the new surface in the uncanny zone, not the crafted zone."],
      .bullet [.text "Convergence: no single book frames the intake procedure, but all three entail it — the existing vocabulary is the standard to obey (About Face), the rule-set to repeat (Designing Interfaces), and the thing you must match fully or diverge from visibly (Universal Principles)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Before a new surface's first unit: the token/component inventory of ", .val .xconSiblingScreens 0 [.sep "≥", .num 0], .text " sibling screens is extracted and cited; the new surface's tokens diff clean against it (the ", .ref .XCON_5, .text " ", .val .xconTokenMatch 0 [.num 0, .sep "%"], .text "-or-deliberately-distinct test); any improvement introduced (a better popover, a new chip style) is either propagated to all surfaces sharing the role in the same change or logged as an approved, written staged migration."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A new tab built in a visibly different idiom than its neighbors — new radius, new spacing, new control styles; a redesigned marker style shipped on one canvas while sibling canvases keep the old one, with no migration plan."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The new tab assembled from the app's own components and tokens, with craft spent inside that envelope; the improved marker rolled out to every canvas in the same change, or its staged rollout explicitly approved and logged."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (procedure)."] },
    { kind := .score, label := "Score (0–10).",
      head := [.text " [derived — rungs built from this entry's own Objective test, converging the three books named in its Grounding]"],
      lines := [
      .rung true 0 "0" [.text " — the new surface is built in a visibly different idiom than its neighbors (new radius, spacing, control styles), with no sibling inventory taken *[derived — About Face p.", .num .source "430", .text " \"obey standards\" violated at the first step; Designing Interfaces grid/similarity absent, pp.", .num .source "216-218", .text "]*."],
      .rung true 2 "2" [.text " — a token/component inventory exists from only one sibling screen, not the required ", .val .xconSiblingScreens 0 [.sep "≥", .num 0], .text " *[derived — from this entry's own Objective test]*."],
      .rung true 3 "3" [.text " — ", .num .rung "≥2", .text " near-miss axes surface when the new surface is token-diffed against the inventory ", .source "*(Universal Principles — Uncanny Valley p.242, applied to the new-surface case)*", .text "."],
      .rung true 4 "4" [.text " — ", .num .rung "≥1", .text " newly-invented control duplicates a role an existing component already serves ", .source "*(Designing Interfaces — Gestalt Similarity p.218)*", .text "."],
      .rung true 5 "5 — THRESHOLD:" [.text " a token/component inventory of ", .val .xconSiblingScreens 0 [.sep "≥", .num 0], .text " sibling screens is extracted and cited before the new surface's first unit *[derived — from this entry's Objective test, converging About Face p.", .num .source "430-431", .text ", Designing Interfaces pp.", .num .source "216-218", .text ", Universal Principles p.", .num .source "242", .text "]*."],
      .rung true 6 "6" [.text " — exactly one near-miss axis when the new surface is diffed against the inventory ", .source "*(Universal Principles p.242)*", .text "."],
      .rung true 7 "7" [.text " — every recurring role on the new surface uses the app's existing components ", .source "*(Designing Interfaces p.218)*", .text "."],
      .rung true 8 "8" [.text " — the new surface is a ", .val .xconTokenMatch 0 [.num 0, .sep "%"], .text " token match against the inventory, or a deliberately distinct, documented treatment ", .source "*(Universal Principles p.242 — the ✓ standard)*", .text "."],
      .rung true 9 "9" [.text " — any improved treatment introduced (better popover, new chip style) is propagated to all surfaces sharing the role in the same change, or a written staged migration exists and is approved/logged ", .source "*(About Face p.430-431 — \"truly superior alternative\" correctly applied and documented)*", .text "."],
      .rung true 10 "10" [.text " — matches the ✓ case fully: the new surface is assembled entirely from the app's own components and tokens, craft spent inside that envelope, and any improvement is rolled out product-wide or explicitly staged/approved *[derived — convergence of About Face pp.", .num .source "430-431", .text ", Designing Interfaces pp.", .num .source "216-218", .text ", Universal Principles p.", .num .source "242", .text "]*."],
      .plain [.text "> Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived: constituents rate About Face (standards/rigidity) med, Universal Principles (uncanny) med, Designing Interfaces (similarity/grid) high — majority med."] } ]
  gap := ["", "---", ""]
}

def prose2 : Block := .prose [
  [.text "## Scoring-conversion notes — cross-book observable-definition conflicts"],
  [.text "1. **Near-duplicate threshold (", .ref .XCON_3, .text ").** About Face's expert defines a near-duplicate as two non-identical values for one role within **20%** of each other; Refactoring UI's expert anchors the minimum legitimate separation of adjacent *scale steps* at **≥25%** (with <10% as the 0-band). The two thresholds measure different objects (role-duplicates vs scale-step spacing) and are kept on separate criteria (C3 vs C1/C2), but reviewers should note the 20–25% band is contested territory between the books."],
  [.text "2. **Weight splits (noted in the Weight lines).** ", .ref .XCON_2, .text ": About Face med-high vs Refactoring UI medium → med. ", .ref .XCON_3, .text ": About Face med vs Designing Interfaces/Refactoring UI high → high. ", .ref .XCON_6, .text ": name-match med vs deep-link high (same source book, two entries) → high. ", .ref .XCON_8, .text ": Krug med vs Postel high (Postel's high is grounded in the input half, filed under ", .ref .FORM_1, .text "/3) → med."],
  [.text "No other genuine observable-definition conflicts found: the books' tests for consistency, design language, uncanny near-match, nav diffing, and landing contracts are complementary rather than contradictory."],
  []
]

def doc : Doc := {
  file := "cross-surface-consistency.md"
  blocks := [prose1, .rule XCON_1, .rule XCON_2, .rule XCON_3, .rule XCON_4, .rule XCON_5, .rule XCON_6, .rule XCON_7, .rule XCON_8, .rule XCON_9, prose2] }

end DesignRules.Lib.CrossSurfaceConsistency
