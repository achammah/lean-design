import DesignRules.Basic

/-! The rule file `spacing-systems.md` as source. -/

namespace DesignRules.Lib.SpacingSystems
open DesignRules

def prose1 : Block := .prose [
  [.text "# Spacing Systems"],
  [],
  [.text "Whitespace as structure. Pillars: 1, 4."],
  [],
  [.text "---"],
  []
]

def SPACE_1 : Rule := {
  id := .SPACE_1
  title := "Start with too much whitespace, then remove"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Give elements more room than feels necessary, then pull back; the habitual inverse (add margin until it stops looking bad) yields only the minimum room needed to not look broken. Deliberately dense views are a conscious exception, never a fallback."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.67 Mechanism: the add-until-ok habit optimizes for \"not broken,\" never for great — the stopping condition itself is wrong."],
      .bullet [.text "Refactoring UI, p.69 Mechanism: per-element judgment systematically underestimates the spacing the whole composition needs."],
      .bullet [.text "Sanctioned exception: a hockey \"Game Summary\" dashboard deliberately keeps stats and box-score rows tightly packed because info-density is the explicit goal there (p.69) — density by stated intent, not by drift."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " The book's own diagnostic: reduce a panel's padding ", .val .spacePaddingProbe 0 [.num 0, .sep "–", .num 1, .sep "%"], .text " — no visible harm = it was never generously spaced. Inverse probe: DOUBLE the current padding — if the doubled version still looks acceptable rather than absurdly empty, the original was under-spaced. Density is set before any value `[derived]`: from how often the screen is used, how heavy its decisions are and the visitor's mode. Three bands: spacious ", .val .spaceBandSpacious 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", standard ", .val .spaceBandStandard 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", dense ", .val .spaceBandDense 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ". A working screen takes the standard band by default; the spacious band is for pages; a tool that is used all day on many rows may take the dense band. A dense tool states its band: that statement is the intent this principle asks of a tight view. A stated dense view is not probed by doubling `[derived]`: it is judged by the band it states, and the rungs below read their probes on the views that state no dense band. The bands size the gaps and paddings of regions and cards; the gap between two controls (", .ref .SPACE_2, .text ") and the inner padding of a control or a table cell (", .ref .TABLE_1, .text ") keep the values of their own rules. Density is a style setting of the design record `[derived]`, and standard is the default. A container outside the table of the picked band = flag. Standard: a side or compact panel pads ", .val .spaceDensityPanelPad 0 [.num 0, .sep "px"], .text ", a card ", .val .spaceDensityCardPad 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", and the page edge ", .val .spaceDensityPageEdge 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ". Sections stand ", .val .spaceDensitySectionGap 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " apart. Navigation rows are ", .val .spaceDensityNavRow 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " tall and ", .val .spaceDensityNavRowGap 0 [.num 0, .sep "px"], .text " apart; table rows keep ", .ref .TABLE_1, .text ". A side bar is ", .val .spaceDensitySideBar 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " wide and a top bar ", .val .spaceDensityTopBar 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " tall. Spacious, for showcase pages: sections stand ", .val .spaceSpaciousSectionGap 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " apart, one of the two gaps that may pass the spacious band; the other is the gap between the navigation and the hero headline, set below. A card pads ", .val .spaceSpaciousCardPad 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", or ", .val .spaceSpaciousCardPadPhone 0 [.num 0, .sep "px"], .text " on a phone. A heading stands ", .val .spaceSpaciousHeadingGap 0 [.num 0, .sep "px"], .text " above its content, ", .val .spaceSpaciousHeadingGapPhone 0 [.num 0, .sep "px"], .text " on a phone. The navigation stands ", .val .spaceSpaciousHeroGap 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " above the hero headline, ", .val .spaceSpaciousHeroGapPhone 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " on a phone. Dense: the dense band above."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A \"50 customer reviews\" card gives its rating bars, headline, and \"Write a review\" button only the minimum padding needed to avoid touching the card's edge — every element sits at the bare edge of \"not broken.\""] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The identical card, same content, same colors — just substantially more internal padding around the rating list and more gap before the CTA section — reads as calmer and more premium with zero content change. (A stats dashboard stays tight by stated intent.)"] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-17 (p.66–69 — tight/loose reviews-card pair; the deliberately-dense dashboard exception)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " regions where content sits at bare \"just not touching\" distance (", .num .rung "<8px", .text ") from its container edge — the add-until-not-broken stopping condition everywhere ", .source "*(source: Refactoring UI p.67 — ✗ review card)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "≤1", .text " bare-edge region, but doubling the padding of all ", .num .rung "3", .text " sampled containers still looks acceptable — the whole surface is under-spaced by the book's own diagnostic ", .source "*(source: Refactoring UI p.67 doubling diagnostic)*", .text "."],
      .rung false 4 "4" [.text " — doubling looks clearly over-empty on ", .num .rung "1–2", .text " of ", .num .rung "3", .text " sampled containers; the rest remain under-spaced ", .source "*(source: Refactoring UI p.67–69)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " doubling looks clearly over-empty on all ", .val .spaceSampledContainers 0 [.num 0], .text " sampled containers AND a ", .val .spacePaddingProbe 0 [.num 0, .sep "–", .num 1, .sep "%"], .text " padding reduction on a representative panel produces visible harm (grouping/calm degrades) — the originals were genuinely generous ", .source "*(source: Refactoring UI p.67–69 — reduction + doubling probes)*", .text "."],
      .rung false 6 "6" [.text " — + zero content elements at bare-edge (", .num .rung "<8px", .text ") distance anywhere on the surface ", .source "*(source: Refactoring UI p.67)*", .text "."],
      .rung false 7 "7" [.text " — + every tightly-packed region is an explicit info-density context (dashboard/box score/data table); no density by drift ", .source "*(source: Refactoring UI p.69 — hockey Game Summary exception, density by stated intent)*", .text "."],
      .rung false 8 "8" [.text " — + gaps before section boundaries/CTA blocks measurably larger than intra-section gaps — per-element generosity carried up to composition level ", .source "*(source: Refactoring UI p.69; p.96–99 group-spacing floors)*", .text " `[derived: Refactoring UI pp.", .num .source "69+96–99", .text "]`."],
      .rung false 10 "10" [.text " — composition reads calmer/premium at a squint with zero content change vs a denser variant; every density exception is by stated intent, never as an excuse ", .source "*(source: Refactoring UI p.66–69 — ✓ \"50 customer reviews\" card)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — RU#8: whitespace discipline is load-bearing across nearly every other principle's legibility."] } ]
  gap := [""]
}

def SPACE_2 : Rule := {
  id := .SPACE_2
  title := "Non-linear scales for spacing, sizing, type"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Use a constrained scale where adjacent steps differ ", .val .spaceStepGrowth 0 [.sep "≥~", .num 0, .sep "%"], .text ", tight at the small end and geometric at the large end; hand-rounded values, never fractional modular-scale artifacts. The steps of a type scale are judged by ", .ref .TYPE_1, .text " `[derived]`. Every spacing value sits on a ", .val .spaceGridUnit 0 [.num 0, .sep "px"], .text " grid `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.71 Mechanism: perception is relative (p.71)"],
      .bullet [.text "Refactoring UI rule of thumb, p.72"],
      .bullet [.text "Refactoring UI on type: a modular ratio scale ends up with many sizes that fall between pixels and \"you usually need more sizes\" than a clean ratio provides (p.104) — hence hand-crafted rounded scales for interface work."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For every adjacent scale pair compute (v₂−v₁)/v₁ ", .val .spaceStepGrowth 0 [.sep "≥ ~", .num 0, .sep "%"], .text ". Type scale: its steps are judged by ", .ref .TYPE_1, .text " `[derived]`; here every value a whole (non-fractional) pixel — any `.xxx`px value is an unrounded modular artifact. Screen audit: sample ", .val .spaceSampledValues 0 [.sep "≥", .num 0], .text " padding/margin values — clustering on a small repeated set = designed; scattered ad hoc values = assembled (DI p.", .num .source "493", .text " spacing-audit test). Every margin, padding, gap and fixed height is a multiple of ", .val .spaceGridUnit 0 [.num 0, .sep "px"], .text ", from one scale that holds ", .val .spaceScaleRequiredSteps 0 [.num 0, .sep " and ", .num 1], .text " `[derived]`. A sampled value off that grid = flag, except a nudge of ", .val .spaceNudgeMax 0 [.num 0, .sep "px"], .text " inside a control. An arbitrary value off the scale in the styles (`", .num .example "mt-[13px]", .text "`, an inline px value) = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A hotel card with paddings of 26/24/12/15/21/25/13/22px — adjacent values like 24px/26px differ by under 10%, an imperceptible, wasted distinction; a 4:5-ratio type scale from a 16px base emitting 12.8, 25, 31.25, 39.06px. Paddings of 11, 13 and 18px; a scale of multiples of 8 only, with no 4 and no 12."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A 16px-base spacing scale — 4, 8, 12, 16, 24, 32, 48, 64, 96, 128… — every step ≥25% (4→8 = 100%, 512→640 = 25%); a hand-set 12/14/16/18/20/24/30/36/48/60/72px type scale, every value a round pixel, steps widening as sizes grow. On an app screen at standard density `[derived]`: 8 as the main rhythm, 16px between cards, 24px inside a card, 12px between bordered controls, 24px between the visible glyphs of controls that have no border."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-03 (p.70–74 — arbitrary-pixel hotel card vs the 16px-multiple scale bar chart; p.99–107 — the 10-font-size listing card vs the hand-crafted 12–72px scale)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥3", .text " adjacent scale pairs differ by under ", .num .rung "~25%", .text " (imperceptible distinctions) AND ", .num .rung "≥2", .text " fractional-px (`.xxx`px) values in use ", .source "*(source: Refactoring UI p.71–72 — \"no two values... closer than about 25%\"; p.104 — \"31.25px, 39.063px, 48.828px\" modular artifacts)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "1–2", .text " adjacent pairs under ", .num .rung "25%", .text ", or values scattered ad hoc with no repeated set ", .source "*(source: Refactoring UI p.72; Designing Interfaces p.493 spacing-audit test)*", .text "."],
      .rung false 4 "4" [.text " — all in-use pairs ", .val .spaceStepGrowth 0 [.sep "≥~", .num 0, .sep "%"], .text ", but ", .num .rung "1", .text " fractional-px value remains or the sampled values cluster imperfectly ", .source "*(source: Refactoring UI p.71–72)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " all adjacent in-use pairs ", .val .spaceStepGrowth 0 [.sep "≥~", .num 0, .sep "%"], .text " AND zero fractional-px values AND ", .val .spaceSampledValues 0 [.sep "≥", .num 0], .text " sampled padding/margin values cluster on a small repeated set (", .val .spaceDistinctSet 0 [.sep "≤", .num 0], .text " distinct) ", .source "*(source: Refactoring UI p.72, p.104; Designing Interfaces p.493)*", .text "."],
      .rung false 6 "6" [.text " — + no improvised off-scale value observed anywhere (the scale has enough steps for real usage) ", .source "*(source: Refactoring UI p.104 — \"you usually need more sizes\")*", .text "."],
      .rung false 8 "8" [.text " — + steps are non-linear: tight at the small end, absolute increments widening at the large end (e.g. ", .num .example "4→8", .text " vs ", .num .example "96→128", .text ") ", .source "*(source: Refactoring UI p.71 — the 33%-vs-4% relative-perception mechanism)*", .text "."],
      .rung false 10 "10" [.text " — full hand-rounded geometric scale matching the book's ✓ example — every spacing step ", .val .spaceStepGrowth 0 [.sep "≥", .num 0, .sep "%"], .text ", every value a round pixel, progression widens with size ", .source "*(source: Refactoring UI p.70–74, p.99–107 — 16px-multiple spacing bar chart + 12–72px type scale)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — RU#9: a foundational system decision governing consistency across the entire product (DI#33's spacing-audit umbrella concurs, high)."] } ]
  gap := [""]
}

def SPACE_3 : Rule := {
  id := .SPACE_3
  title := "Make nearly-identical values exactly identical"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " If two spacings/sizes/colors are almost the same, make them the same; every difference must have an articulable reason or be removed."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "About Face, Ch17, p.423"],
      .bullet [.text "Mechanism: near-identical-but-not-identical values read to the eye as unintentional sloppiness even when each instance looks acceptable in isolation — the mismatch itself signals \"not designed,\" independent of the individual values."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Measure every value serving one functional purpose on a screen (all section gaps, all body text sizes): count distinct values within ", .val .spaceNearDupTol 0 [.num 0, .sep "%"], .text " of each other that are not byte-for-byte identical — target ", .val .spaceNearDupPairs 0 [.num 0], .text " near-duplicates; differences are either exact or categorically distinct (", .num .example "16 vs 32", .text ", not ", .num .example "16 vs 15", .text "). The opposite pole `[derived]`: one spacing value used for every gap on a screen gives every element equal weight = flag (", .ref .SPACE_4, .text " needs at least two steps). Corner radii follow the same discipline: one small scale; a box inside a padded box takes outer radius = inner radius + padding + the width of any border (past ", .val .spaceRadiusPaddingLimit 0 [.num 0, .sep "px"], .text " of padding each layer keeps its own radius `[derived]`), and up to that padding a padded parent and its child never share one radius. The icon side of a control takes ", .val .spaceIconPadDelta 0 [.sep "about ", .num 0, .sep "px"], .text " less padding than its text side, so that the two sides look equal (an optical correction inside one control, not a near-duplicate pair). A nested radius is never under ", .val .spaceNestedRadiusMin 0 [.num 0, .sep "px"], .text " unless it is zero by design `[derived]`. Compute each one: a radius under that and not zero = flag."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Card A has 16px internal padding, Card B (same component, different screen) has 15px, Card C has 18px — each hand-tuned in isolation, none of the differences serving any purpose. A 2px chip inside a 12px card with 10px padding."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One padding token (16px) everywhere the card pattern appears; a card that genuinely needs more room (e.g. one containing a chart) takes a distinctly different token (32px), not an incidental nudge. A 4px chip in that card, or a square one by design."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (measurement discipline, not a rendered example)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " near-duplicate pairs (values within ", .val .spaceNearDupTol 0 [.num 0, .sep "%"], .text " of each other, not byte-identical) serving the same functional purpose AND ", .num .rung "≥2", .text " deviating instances of the same component pattern ", .source "*(source: About Face Ch17, p.423)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " near-duplicate pair, or exactly ", .num .rung "1", .text " deviating instance of an otherwise-reused pattern ", .source "*(source: About Face p.423)*", .text "."],
      .rung false 4 "4" [.text " — ", .val .spaceNearDupPairs 0 [.num 0], .text " near-duplicate pairs, but some remaining differences are not yet categorically distinct (e.g. ", .num .example "16 vs 20", .text ", not clearly a different token) ", .source "*(source: About Face p.423)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .spaceNearDupPairs 0 [.num 0], .text " near-duplicate pairs measured AND the same component pattern uses a byte-identical value everywhere it appears ", .source "*(source: About Face p.423 — \"make that spacing exactly the same\")*", .text "."],
      .rung false 7 "7" [.text " — + every intentional difference is categorically distinct (", .num .example "16 vs 32", .text ", a different token — never an incidental nudge like ", .num .example "16 vs 15/18", .text ") ", .source "*(source: About Face p.423)*", .text "."],
      .rung false 10 "10" [.text " — + every surviving distinct value maps to an identifiable functional reason (e.g. a chart-bearing card takes a distinctly different token than a plain card), matching the book's ✓ example ", .source "*(source: About Face p.423)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — AF#2: a hygiene/craft signal that compounds visual-noise perception but rarely blocks task completion alone."] } ]
  gap := [""]
}

def SPACE_4 : Rule := {
  id := .SPACE_4
  title := "Space within a group < space between groups"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " With no border/background separating groups, equal spacing above and below an element makes its membership ambiguous; intra-group space must be strictly smaller than inter-group space — labels/inputs, list items, headings, icon rows alike. A heading takes more space above it than below it, and each level of nesting takes one step of indent `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.99 Its fixes: 20px between / 10px within a label-field pair (2:1); 6px icon-to-count / 36px to the next group (6:1); 36px between bullets / 24px within (1.5:1, the floor of the grouping) (pp.96–99)."],
      .bullet [.text "Counted `[derived]`: on ", .num .source "442", .text " of ", .num .source "530", .text " whole screens the distance between two subjects is at least the distance inside one; on ", .num .source "284", .text " of ", .num .source "530", .text " it is half as much again or more."],
      .bullet [.text "Designing Interfaces, p.218 — the same floor from Gestalt: intra-group gap strictly smaller, a ≥2× ratio defensible (label-to-field 4px, group-to-group ≥24px)."],
      .bullet [.text "Universal Principles: proximity is among the strongest ways to show relatedness and generally beats competing cues such as similarity. (p.196) Mechanism: get spacing wrong and the misparse wins regardless of styling — a lack of proximity produces \"the perception of multiple, disparate chunks.\""] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Measure gap-above vs gap-within any spacing-grouped pair: within < between strictly, target ", .val .spaceGroupRatio 0 [.sep "~", .num 0, .sep ":", .num 1], .text "; equal gaps (", .num .example "20px/20px", .text ") fail. The two numbers of the library relate so `[derived]`: under ", .val .gestGroupGapRatioPass 1 [.num 0, .sep ".", .num 1], .text " times the grouping itself fails (", .ref .GEST_1, .text ", ", .ref .GEST_5, .text ", ", .ref .GEST_6, .text ", ", .ref .DENS_2, .text ", ", .ref .NAV_3, .text "); this rule passes at ", .val .spaceGroupRatio 0 [.num 0, .sep ":", .num 1], .text ", and an app screen is written at that ratio. Label-to-referent distance < label-to-any-unrelated-element distance. Where a group cannot take that gap, a hairline carries the grouping; a line is never doubled by a large gap `[derived]`."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A billing form gives 20px above AND below \"Street address\" — the label floats equidistant between two fields, ambiguous which it names; list bullets spaced exactly at the wrapped-line height, so item boundaries vanish."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " 20px above the label, 10px to its own input; 6px icon-to-count, 36px to the next icon group."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-05 (p.96–99 — form/list/icon-row triad), UP-03 (p.197 — the Big Bend Trail sign misread vs corrected grouping)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " spacing-grouped pairs (label/field, list items, heading/paragraph, icon/count) with equal or inverted gap-within vs gap-between ", .source "*(source: Refactoring UI p.99; Designing Interfaces p.218; Universal Principles p.196)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " equal/inverted pair, or any measured group's between:within ratio under ", .num .rung "1.5:1", .text " (visually ambiguous) ", .source "*(source: Refactoring UI p.96–99)*", .text "."],
      .rung false 4 "4" [.text " — within < between strictly on every group, but the ratio is under ", .num .rung "2:1", .text " on at least one ", .source "*(source: Refactoring UI p.96–99 — its own fixes run ~2:1)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " within < between strictly on every measured group AND the ratio is ", .val .spaceGroupRatio 0 [.sep "≥", .num 0, .sep ":", .num 1], .text " everywhere ", .source "*(source: Refactoring UI p.96–99 — 20px/10px label-field, 36px/6px icon groups)*", .text "."],
      .rung false 7 "7" [.text " — + every label is measurably closer to its own referent than to any unrelated element ", .source "*(source: Universal Principles p.196)*", .text "."],
      .rung false 10 "10" [.text " — + inter-item gap exceeds the intra-item wrapped-line gap in every list, so boundaries never vanish ", .source "*(source: Universal Principles p.197 — Big Bend Trail sign misread vs corrected grouping; Refactoring UI p.96–99)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — majority: DI#7 high (foundational for any control-dense screen) + UP-Proximity high, vs RU#13 med (noted: RU treats it as a narrow micro-pattern)."] } ]
  gap := [""]
}

def SPACE_5 : Rule := {
  id := .SPACE_5
  title := "Whitespace is the grouping mechanism, not decoration"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Proximity/whitespace signals structure before any label is read; use space first, and where repositioning is impossible, a shared container corrects the grouping (see ", .ref .GEST_3, .text ")."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces, p.218. Mechanism: grouping is perceived pre-attentively from position alone — structure is read before a single label is."],
      .bullet [.text "Universal Principles guideline, p.196 Mechanism: grouping via proximity makes related elements read as related."],
      .bullet [.text "Universal Principles (Uniform Connectedness), p.246 — the sanctioned fallback when elements cannot be repositioned."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " For each control: its nearest neighbor by measured distance must be its own label/group. Any control equidistant-or-closer to an unrelated element = misgrouping. Direct labels on data displays; a legend forcing back-and-forth lookup fails where direct labeling fits."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A form field whose label sits 20px above it while the next question's label sits only 16px below — the field visually reads as belonging to the wrong label."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Label-to-field 4–8px; group-to-group ≥24px; the grouping legible at a squint, before any text is read."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-07 (Fig. 4-12, p.218 — grouped controls vs isolated groups outlined in red)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2", .text " controls whose nearest neighbor by measured distance is NOT their own label/group ", .source "*(source: Designing Interfaces p.218)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " misgrouped control, or group boundaries merge/misparse when the surface is blurred ", .source "*(source: Designing Interfaces p.218)*", .text "."],
      .rung false 4 "4" [.text " — every control's nearest neighbor is its own group, but squint legibility still fails (boundaries not perceptible from position alone) ", .source "*(source: Designing Interfaces Fig.4-12, p.218)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every control's nearest neighbor is its own label/group AND group boundaries are perceptible from position alone under blur, before any text is read ", .source "*(source: Designing Interfaces p.218; Universal Principles p.196 — grouping \"reduces complexity... reinforces relatedness\")*", .text "."],
      .rung false 7 "7" [.text " — + data displays use direct labels wherever they fit, with no forced legend/key lookup ", .source "*(source: Universal Principles p.196)*", .text "."],
      .rung false 10 "10" [.text " — + every set that cannot be repositioned is corrected via a shared container/background, so no misgrouped set is left with neither proximity nor a common region ", .source "*(source: Universal Principles p.246 — Uniform Connectedness)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — DI#7 high + UP-Proximity high (proximity \"will generally overwhelm competing visual cues\"); no dissent."] } ]
  gap := [""]
}

def SPACE_6 : Rule := {
  id := .SPACE_6
  title := "Interactive targets: size and separation floors"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Targets meet and exceed the ", .val .spaceTouchFloor 0 [.sep "~", .num 0, .sep "px"], .text " class floor on BOTH axes (the hit area, not the glyph); adjacent interactive elements get ", .val .spaceAdjGap 0 [.sep "≥", .num 0, .sep "px"], .text " separation, and opposite-intent pairs (accept/deny, save/delete) get ", .val .spaceOppositeGap 0 [.sep "≥", .num 0, .sep "px"], .text " or a distinct grouping. On a desktop screen driven by a pointer the size floor is ", .val .spacePointerFloor 0 [.num 0, .sep "px"], .text ", and no target is ever under ", .val .spaceNeverUnder 0 [.num 0, .sep "px"], .text " `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX (Fitts), p.15 And, p.18 — size damages FELT usability even at zero errors. Published minimums (Table 2-1, p.18: Apple 44×44pt, Material 48×48dp, WCAG 44px, NN/g 1×1cm) are floors, p.18."],
      .bullet [.text "Laws of UX on separation, p.19, so overlap onto neighbors is inevitable; Google's guidance quoted, p.19. The book's own failure case is LinkedIn's accept/deny sitting so close together that picking one without hitting the other takes real effort (p.21); Apple CarPlay's \"ample space between interactive elements\" is the fix (p.22)."],
      .bullet [.text "About Face, Ch17, p.423 Mechanism: crowding is a functional defect — it raises error rate and cognitive load, not merely \"looks bad.\""] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Scripted: `getBoundingClientRect()` width AND height ", .val .spaceTouchFloor 0 [.sep "≥", .num 0], .text " for every interactive node (`<button>`/`<a>`/`role=\"button\"`/checkbox); either axis failing = fail. Edge-gap (not center distance) between adjacent interactive bounding boxes ", .val .spaceAdjGap 0 [.sep "≥", .num 0, .sep "px"], .text "; destructive-vs-benign adjacent pairs ", .val .spaceOppositeGap 0 [.sep "≥", .num 0, .sep "px"], .text " OR different row/zone + different visual treatment. Per screen, count control pairs whose hit areas nearly touch or whose boundaries lack a consistent gutter — target ", .val .spaceNearTouching 0 [.num 0], .text ". Pointer reading `[derived]`: on a desktop screen driven by a mouse the size floor is ", .val .spacePointerFloor 0 [.num 0, .sep "px"], .text " on both axes (never under ", .val .spaceNeverUnder 0 [.num 0, .sep "px"], .text "); ", .val .spaceTouchFloor 0 [.num 0, .sep "px"], .text " stays the floor wherever touch is possible. The rungs below read \"the ", .val .spaceTouchFloor 0 [.num 0, .sep "px"], .text " floor\" with this reading."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 20×20px delete icon that IS the tap target inside a 44px row; ✕/✓ circles 4px apart, same size and fill, on a mobile request card."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The 20px glyph inside a 44×44 transparent hit area; accept as a filled primary, deny as a ghost button at the opposite side, 8dp+ of edge gap — spacing AND contrast both signal \"don't chain-tap.\""] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-02 (Fig. 2-2/Table 2-1, pp.18–20 — touch-accuracy heat map + minimums table), LU-03 (Fig. 2-5 vs 2-6, p.22 — LinkedIn cramped vs CarPlay spaced)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0" [.text " — any primary/frequent action's hit area fails the ", .val .spaceTouchFloor 0 [.sep "≥", .num 0, .sep "px"], .text " floor on either axis (`getBoundingClientRect()`), or ", .num .rung "≥3", .text " interactive nodes fail ", .source "*(source: Laws of UX p.18 — Table 2-1, Apple 44×44pt/Material 48×48dp/WCAG 44px floors)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "1–2", .text " non-primary, edge-case controls fail the ", .val .spaceTouchFloor 0 [.num 0, .sep "px"], .text " floor, or ", .num .rung "≥2", .text " adjacent interactive pairs have closest-edge gap under ", .val .spaceAdjGap 0 [.num 0, .sep "px"], .text " ", .source "*(source: Laws of UX p.18–19)*", .text "."],
      .rung false 4 "4" [.text " — all interactive nodes pass the ", .val .spaceTouchFloor 0 [.num 0, .sep "px"], .text " floor on both axes, but a small glyph (", .val .spaceTouchFloor 0 [.sep "<", .num 0, .sep "px"], .text ") IS the tap target somewhere ", .source "*(source: Laws of UX p.18)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " all interactive nodes measure ", .val .spaceTouchFloor 0 [.sep "≥", .num 0, .sep "px"], .text " on both axes (", .val .spacePointerFloor 0 [.sep "≥", .num 0, .sep "px"], .text " with a pointer on a desktop, never under ", .val .spaceNeverUnder 0 [.num 0, .sep "px"], .text " `[derived: the pointer reading]`) AND every adjacent-pair edge gap is ", .val .spaceAdjGap 0 [.sep "≥", .num 0, .sep "px"], .text " ", .source "*(source: Laws of UX p.18 floor table; p.19 — Google's)*", .text "."],
      .rung false 7 "7" [.text " — + every destructive/irreversible-vs-benign adjacent pair has ", .val .spaceOppositeGap 0 [.sep "≥", .num 0, .sep "px"], .text " edge gap OR sits in a different row/zone with distinct visual treatment ", .source "*(source: Laws of UX p.21–22 — LinkedIn accept/deny cramped-failure vs Apple CarPlay \"ample space\" fix)*", .text "."],
      .rung false 8 "8" [.text " — + every small glyph is wrapped in an invisible padded hit area rather than being the tap target itself ", .source "*(source: Laws of UX p.18–19 — fingertip/target-size mechanism)*", .text "."],
      .rung false 10 "10" [.text " — + high-frequency or error-costly actions (primary CTA, submit, delete) measure visibly above the floor, ", .val .spaceBigTarget 0 [.sep "≥", .num 0, .sep "px"], .text " on both axes ", .source "*(source: Laws of UX p.18)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — LU#2 high (undersized targets damage felt usability even at zero errors) + LU#3 high (mis-taps on opposite-intent actions are high-cost) + AF#6 high (crowding ties directly to error rate); unanimous."] } ]
  gap := [""]
}

def SPACE_7 : Rule := {
  id := .SPACE_7
  title := "Edges and insets have floors [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Text sits at least ", .val .spaceTextInsetMin 0 [.num 0, .sep "px"], .text " inside its container and ", .val .spaceWindowEdgeMin 0 [.num 0, .sep "px"], .text " from the window edge, and the two side margins of a page match `[derived]`."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states the numbers; impeccable and taste-skill state them. ", .ref .SPACE_1, .text " entails the floor: content at a bare edge is the add-until-not-broken stopping point."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Text to the edge of a bordered or filled container: under ", .val .spaceTextInsetMin 0 [.num 0, .sep "px"], .text " = fail; ", .val .spaceTextInsetTarget 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " is the target. (b) Body text to the window edge: under ", .val .spaceWindowEdgeMin 0 [.num 0, .sep "px"], .text " = fail, or under ", .val .spaceWindowEdgePhone 0 [.num 0, .sep "px"], .text " on a window ", .val .spacePhoneWidthMax 0 [.num 0, .sep "px"], .text " wide or less. (c) Left and right content margins differ by at most ", .val .spaceSideMarginDelta 0 [.num 0, .sep "px"], .text " at each of the widths ", .val .spaceMarginCheckWidths 0 [.num 0, .sep ", ", .num 1, .sep ", ", .num 2, .sep " and ", .num 3, .sep "px"], .text ". (d) Cards in a sideways scroller keep the same inset at both ends."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A chip whose text touches its border; body text 8px from a phone edge."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Text 12px inside its chip; 16px side margins on the phone, equal on both sides."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " Text touches the edge of its container, or body text runs past the window-edge floor, on more than one element `[derived]`."],
      .rung false 3 "3" [.text " one text inset or one window edge under its floor, or side margins that differ at one checked width `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every text inset holds ", .val .spaceTextInsetMin 0 [.num 0, .sep "px"], .text ", every window edge holds its floor, and both side margins match at every checked width `[derived]`."],
      .rung false 7 "7" [.text " + text insets sit at ", .val .spaceTextInsetTarget 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ", and every sideways scroller keeps the same inset at both ends `[derived]`."],
      .rung false 10 "10 — ✓" [.text " Every inset on the target and every margin equal, at every width; nothing reads as squeezed against an edge `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): derived principle; text at an edge reads as broken in every style, but it rarely blocks a task alone."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "spacing-systems.md"
  blocks := [prose1, .rule SPACE_1, .rule SPACE_2, .rule SPACE_3, .rule SPACE_4, .rule SPACE_5, .rule SPACE_6, .rule SPACE_7] }

end DesignRules.Lib.SpacingSystems
