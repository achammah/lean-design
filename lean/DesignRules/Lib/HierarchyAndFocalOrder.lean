import DesignRules.Basic

/-! The rule file `hierarchy-and-focal-order.md` as source. -/

namespace DesignRules.Lib.HierarchyAndFocalOrder
open DesignRules

def prose1 : Block := .prose [
  [.text "# Hierarchy & Focal Order"],
  [],
  [.text "One obvious entry point, a deliberate ranking for everything else. Hierarchy is the strongest \"designed vs assembled\" lever. Pillars: 1, 2, 3."],
  [],
  [.text "---"],
  []
]

def HIER_1 : Rule := {
  id := .HIER_1
  title := "Not all elements are equal"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Deliberately over-emphasize what matters most and de-emphasize everything else; visual prominence must MATCH informational importance. On an app screen `[derived]`: the levels follow the product's priority: first the one fact the user needs now, then the action available next, then the context that changes the decision."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI, p.36, p.37"],
      .bullet [.text "Designing Interfaces, p.210; demonstrated with bare rectangles, p.210, Fig 4-1. Its four independent levers are size, position, density, and background contrast (pp.211–214), p.214."],
      .bullet [.text "Don't Make Me Think, pp.55–56, p.58"],
      .bullet [.text "About Face lists \"Weak visual hierarchy\" among its named forms of visual noise (Ch17, p.423)."],
      .plain [],
      .plain [.text "Mechanism: hierarchy alone — independent of palette, typeface, or layout — is what reads as \"designed\"; without it the user falls back on slowly scanning the page for telling words (Krug, p.58)."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Rank every element by task/business importance (", .num .marker "1", .text "=highest) and separately by visual weight (size × contrast × position); the two rankings' correlation must be strongly positive — any importance-", .num .marker "1", .text " element at visual-rank-", .val .hierVisualRankDefectMin 0 [.num 0], .text "+ is a hierarchy defect. (b) Squint/blur test — reduce the screen to grayscale blobs (blur removes text legibility, keeps size/position/contrast): the single largest, highest-contrast, most isolated blob must be the primary content or CTA; if a decorative or secondary element (ad banner, footer, background image) wins, hierarchy is broken. (c) Count elements sharing the SAME font-weight+color+size combination that are semantically NOT equal in importance — target ", .val .hierEqualTreatmentCollisionsTarget 0 [.num 0], .text "; a screen where ", .val .hierIdenticalDataPointsFail 0 [.sep "≥", .num 0], .text " distinct data points all render at identical weight/size/color fails. (d) For any two elements intended to read as different importance, at least one of {size ratio ", .val .hierSizeRatioLeverMin 0 [.sep "≥", .num 0, .sep ".", .num 1, .sep "×"], .text ", distinct background/contrast treatment, denser grouping+isolation, top-left-quadrant position} must differ; equal on all four = indistinguishable to the squint test = fail. (e) `[derived]` One peak: one primary element, ", .val .hierSecondaryElementsCount 0 [.num 0, .sep " to ", .num 1], .text " secondary, the rest muted. The one number or fact the user came for stands in the first view and is never buried under rows of secondary detail. A screen where everything is small and light has no anchor = fail; a screen where everything is louder = fail (", .ref .HIER_8, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An invoice screen renders \"Amount Due\" and the internal reference ID side by side in the same 14px grey; a full top nav, tab row, and every table cell share that same undifferentiated weight; the blur test lands on a bright ad banner instead of the balance. The eye has no entry point — it reads as a database dump."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Amount Due: $1,240.00\" at 32px semibold in the primary text color (ink) inside a summary panel one neutral grey step off the page; reference ID 12px grey beneath; secondary table columns in smaller grey type, gains and losses in ink with their sign, the one overdue amount in the alert colour beside the word \"Overdue\", the accent kept off it, since a late amount is a state. Same colors, same font, same structure — only the weighting changed — and the blur test lands on the amount first."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-01, DI-02."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — ", .val .hierIdenticalDataPointsFail 0 [.sep "≥", .num 0], .text " semantically-unequal data points render at identical weight+size+color AND the blur/grayscale test is won by a decorative or secondary element (banner, footer, background image) — a database-dump read with no entry point ", .source "*(source: Refactoring UI p.36–37; Designing Interfaces p.210 Fig 4-19; Don't Make Me Think pp.55–56)*", .text "."],
      .rung false 2 "2" [.text " — some hierarchy attempted but ", .num .rung "2–4", .text " equal-treatment collisions of unequal elements remain; the blur test is ambiguous between primary content and ", .num .rung "1–2", .text " secondary elements ", .source "*(source: Refactoring UI p.37; Designing Interfaces p.210)*", .text "."],
      .rung false 3 "3" [.text " — primary content wins the blur test but only barely, and ", .num .rung "≥1", .text " importance-", .num .marker "1", .text " element is still out-weighed by a lower-importance element ", .source "*(source: Don't Make Me Think pp.55–58; Designing Interfaces p.210)*", .text "."],
      .rung false 4 "4" [.text " — every importance-", .num .marker "1", .text " element is visually heaviest; ", .num .rung "≤1", .text " equal-treatment collision remains ", .source "*(source: Don't Make Me Think pp.55–56; Refactoring UI p.36)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — ", .val .hierEqualTreatmentCollisionsTarget 0 [.num 0], .text " semantically-unequal elements share weight+size+color; the primary content/CTA is unambiguously the single largest, highest-contrast, most isolated blob under blur; every pair of unequal elements differs on ", .val .hierEqualLeversMin 0 [.sep "≥", .num 0], .text " of {size ", .val .hierSizeRatioLeverMin 0 [.sep "≥", .num 0, .sep ".", .num 1, .sep "×"], .text ", background/contrast, density+isolation, position} ", .source "*(source: Refactoring UI p.36; Designing Interfaces pp.210–214 Fig 4-1; Don't Make Me Think p.55)*", .text "."],
      .rung false 6 "6" [.text " — a clear secondary tier is legible below the primary — ", .num .rung "2–3", .text " hierarchy levels rankable under blur ", .source "*(source: Designing Interfaces pp.211–214)*", .text "."],
      .rung false 7 "7" [.text " — full primary/secondary/tertiary tiering with adjacent tiers differing on ", .num .rung "≥2", .text " independent levers (size, weight/contrast, background, grouping/position) ", .source "*(source: Refactoring UI p.37; Designing Interfaces pp.211–214)*", .text "."],
      .rung false 8 "8" [.text " — + every de-emphasized text element stays legible — secondary data recedes without dropping below the legibility floor (", .num .rung "≥4.5:1", .text ", or ", .num .rung "≥3:1", .text " for large text) ", .source "*(source: Refactoring UI p.37 \"recedes without becoming illegible\")*", .text " `[derived: Refactoring UI + WCAG operationalization of the floor]`."],
      .rung false 9 "9" [.text " — + grouping and nesting visibly mirror every logical relationship; importance ranking and visual-weight ranking correlate near-perfectly across the whole surface ", .source "*(source: Don't Make Me Think pp.55–56 traits 2–3)*", .text "."],
      .rung false 10 "10" [.text " — full graduated hierarchy reads instantly with zero re-scanning; de-emphasis deliberate and confident end-to-end — the books' own dashboard-fix standard at top-", .num .rung "1%", .text " execution ", .source "*(source: Refactoring UI p.37; Designing Interfaces p.210; Don't Make Me Think p.58)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (Refactoring UI, Designing Interfaces, and Krug all rank it high — \"the most effective tool\" / \"the umbrella principle\"; unanimous)."] } ]
  gap := [""]
}

def HIER_2 : Rule := {
  id := .HIER_2
  title := "Weight/color before size as the emphasis lever"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Size-only hierarchy yields oversized primary and illegible secondary text; use font-weight and color/contrast as the main levers. On an app screen `[derived]`: the levers are weight (the weights of ", .ref .TYPE_1, .text "), the grey tier of a text, size by the ratios of the same rule, and space; never hue."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.38 The fix, pp.38–39. Mechanism: two weights (400/700) plus two greys give four distinguishable emphasis levels at moderate, legible sizes — the book's worked example replaces a 30/24/14px all-regular ladder with exactly that system."] },
    { kind := .test, label := "Objective test.",
      head := [.text " On a single card/component, compute the ratio of largest to smallest font-size in use. A ratio ", .val .hierFontSizeRatioFlag 0 [.sep "> ~", .num 0, .sep ".", .num 1, .sep ":", .num 2], .text " (e.g. ", .num .example "30px", .text " vs ", .num .example "14px", .text " on one card) driven purely by size (all weights = ", .num .example "400", .text ") is flagged; weight/color should carry the differentiation instead, compressing the size ratio toward ", .val .hierFontSizeRatioCompressed 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3, .sep ":", .num 4], .text ". Companion check: a card using ", .val .hierFontWeightsMax 0 [.sep ">", .num 0], .text " font weights or ", .val .hierGreyShadesMax 0 [.sep ">", .num 0], .text " grey shades for text hierarchy has over-fragmented the system (on an app screen the bound is the three weights of ", .ref .TYPE_1, .text " `[derived]`). On an app screen `[derived]` the size ratio of this test is measured between the body text, the labels and the titles of one card: the page title, the figure of a tile and the one leading figure of a screen take their ratios to the body from ", .ref .TYPE_1, .text " and stand outside it. The rungs below read \"size ratio\" with this reading."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A tour card sets the title at 30px/weight-400, the price at 24px/weight-400, and the disclaimer at 14px/weight-400 — one weight throughout, hierarchy done entirely through size, the small print near-unreadable."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Title drops to 24px but goes bold and dark; price stays moderate but bolds; supporting text uses two greys at readable 16–18px instead of shrinking. Two colors, two weights — dark+bold for primary, grey+regular for secondary/tertiary — replace the size gymnastics."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-12."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — hierarchy done entirely through font-size at a single weight (", .num .rung "400", .text ") with a largest/smallest ratio ", .num .rung ">2.5:1", .text " on one component, small text near-illegible ", .source "*(source: Refactoring UI p.38, the 30/24/14px all-regular tour card)*", .text "."],
      .rung false 2 "2" [.text " — size still the dominant lever; ratio ", .num .rung "2.1–2.5:1", .text " with weight/color barely used ", .source "*(source: Refactoring UI p.38)*", .text "."],
      .rung false 4 "4" [.text " — one non-size lever introduced (", .num .rung "≥2", .text " weights OR ", .num .rung "≥2", .text " text colors) but the size ratio still exceeds ", .val .hierFontSizeRatioFlag 0 [.sep "~", .num 0, .sep ".", .num 1, .sep ":", .num 2], .text " ", .source "*(source: Refactoring UI pp.38–39)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — size ratio ", .val .hierFontSizeRatioFlag 0 [.sep "≤~", .num 0, .sep ".", .num 1, .sep ":", .num 2], .text " AND at least one non-size lever (", .val .hierFontWeightsLeverMin 0 [.sep "≥", .num 0], .text " weights or ", .val .hierGreyShadesLeverMin 0 [.sep "≥", .num 0], .text " text greys) carries the differentiation — the flag in the objective test no longer fires ", .source "*(source: Refactoring UI p.38)*", .text "."],
      .rung false 6 "6" [.text " — BOTH weight and color levers in use — primary bold+dark, secondary grey — independent of size ", .source "*(source: Refactoring UI pp.38–39)*", .text "."],
      .rung false 7 "7" [.text " — size ratio compressed toward ", .val .hierFontSizeRatioCompressed 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3, .sep ":", .num 4], .text " with all tiers still distinguishable ", .source "*(source: Refactoring UI pp.38–39 worked example)*", .text "."],
      .rung false 8 "8" [.text " — + smallest running (non-caption) text ", .num .rung "≥16px", .text " (on an app screen the floors of ", .ref .TYPE_1, .text " `[derived]`), comfortably readable — de-emphasis never achieved by shrinking ", .source "*(source: Refactoring UI p.38 \"secondary content that's too small\")*", .text "."],
      .rung false 9 "9" [.text " — + no fragmentation: ", .val .hierFontWeightsMax 0 [.sep "≤", .num 0], .text " font weights AND ", .val .hierGreyShadesMax 0 [.sep "≤", .num 0], .text " grey shades carry the whole text hierarchy (the two-weights + two-greys four-level system); on an app screen the bound of weights is the three of ", .ref .TYPE_1, .text " (", .val .hierFontWeightsPairTarget 0 [.num 0, .sep ", ", .num 1, .sep " and ", .num 2], .text "), never ", .val .typoFontWeightsNever 0 [.num 0, .sep " or ", .num 1], .text ", the Chinese, Japanese and Korean headings of ", .ref .TYPE_1, .text " apart; a weight range the design record picks in ", .ref .TYPE_1, .text " (Light, or Heavy with headings at ", .val .typoWeightsHeavy 1 [.num 0], .text ") holds in place of these three `[derived]` ", .source "*(source: Refactoring UI p.39 mechanism)*", .text "."],
      .rung false 10 "10" [.text " — the ✓ card in full: dark+bold primary, two distinct greys at readable sizes for secondary/tertiary, no size-only crutch anywhere on the component ", .source "*(source: Refactoring UI pp.38–39)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (Refactoring UI: a very common failure mode; directly determines legibility of secondary content)."] } ]
  gap := [""]
}

def HIER_3 : Rule := {
  id := .HIER_3
  title := "Emphasize by de-emphasizing"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " When an element won't \"pop\" however hard it's pushed, soften what competes with it instead."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.46. Mechanism: an accent-colored active nav item still loses against equally high-contrast siblings — the accent adds nothing while every competitor stays loud; softening the INACTIVE items is what finally makes the active one read as selected. Same move at panel scale: a sidebar drops its own background color and sits directly on the page background, letting the main panel read as primary \"without adding anything to it\" (p.47)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For an active/selected state not reading as such: measure the text contrast ratio of the active item vs its siblings against the shared background. If active and inactive contrast ratios are within ", .val .hierContrastGapSiblingsFlag 0 [.sep "~", .num 0, .sep ".", .num 1], .text " of each other (e.g. both near ", .num .example "7:1", .text " on white), color alone cannot win — de-emphasize siblings until their contrast drops meaningfully below the active item's (e.g. active ", .num .example "~9:1", .text ", inactive ", .num .example "~3:1", .text "). On an app screen `[derived]` the softened siblings stay text that is read: never under the third tier of ", .ref .COLOR_5, .text "; the book's lower ratios, here and in the rungs below, are read with this floor. Panel variant: two adjacent regions both carrying distinct background fills while one is meant to dominate = flag; remove the competitor's fill first."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Active \"Orders\" turns purple while \"Dashboard,\" \"Products,\" \"Discounts\" stay solid navy — all four labels high-contrast, nothing leads. A booking-flow sidebar gets its own solid background and fights the main content panel for attention."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Inactive items drop to soft grey while \"Orders\" keeps full contrast and visibly leads; the sidebar loses its background and the main itinerary panel reads as primary with zero added emphasis."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-13."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — the active/selected item and its siblings sit within ", .val .hierContrastGapSiblingsFlag 0 [.sep "~", .num 0, .sep ".", .num 1], .text " contrast points of each other against the shared background (nothing reads as selected), and/or a competing region carries its own filled background while another is meant to dominate ", .source "*(source: Refactoring UI pp.46–47, the purple-\"Orders\"-among-navy ✗)*", .text "."],
      .rung false 2 "2" [.text " — softening attempted but siblings remain ", .num .rung "≥50%", .text " as prominent as the active item ", .source "*(source: Refactoring UI p.46)*", .text "."],
      .rung false 4 "4" [.text " — a measurable but small gap (", .num .rung "<~2.0", .text " contrast points, e.g. ", .num .example "~7:1", .text " vs ", .num .example "~5:1", .text ") — reads as selected but not decisively ", .source "*(source: Refactoring UI p.46)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — the active item's contrast measurably exceeds every sibling's AND exactly one item per nav/group renders at full (body-level+) contrast ", .source "*(source: Refactoring UI p.46)*", .text "."],
      .rung false 6 "6" [.text " — + no adjacent region carries a competing background fill — a would-be-competing sidebar sits on the page background ", .source "*(source: Refactoring UI p.47)*", .text "."],
      .rung false 7 "7" [.text " — contrast gap ", .num .rung "≥3.0", .text " points (e.g. active ", .num .example "~8:1", .text " vs inactive ", .num .example "~4:1", .text ") ", .source "*(source: Refactoring UI p.46)*", .text "."],
      .rung false 8 "8" [.text " — the selected state is achieved by SOFTENING siblings (siblings measurably below default body contrast), not by stacking extra emphasis on the active item ", .source "*(source: Refactoring UI p.46 \"de-emphasize the elements that are competing\")*", .text "."],
      .rung false 9 "9" [.text " — the technique applied consistently at every scale it is needed on the surface (item-level and panel-level) `[derived: Refactoring UI pp.", .num .source "46–47", .text ", both worked scales]`."],
      .rung false 10 "10" [.text " — the ✓ state precisely: inactive items recede to soft grey (", .num .rung "~3:1", .text " in the book; a text that is read never under the third tier of ", .ref .COLOR_5, .text " `[derived]`), active unambiguous at full contrast (", .num .rung "~9:1", .text "), zero competing backgrounds anywhere in view ", .source "*(source: Refactoring UI pp.46–47)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (Refactoring UI: high-value fix for a narrow but common failure — selected-state ambiguity)."] } ]
  gap := [""]
}

def HIER_4 : Rule := {
  id := .HIER_4
  title := "Labels are a last resort"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " `Label: value` on every datum flattens hierarchy and reads as a database dump; drop the label where format/context communicates, fold it into the value as a phrase, or de-emphasize it — EXCEPT in dense scan-heavy views where the user hunts the label (then emphasize the label instead)."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.48 The escape hatches in order of preference: infer from format/context (p.49); fold the label into the value — \"12 left in stock\" vs \"In stock: 12\" (p.49); or keep but visually de-emphasize the label so the data leads (p.51) — the heart-rate card shrinks/lightens \"HEART RATE\" while \"82 BPM\" stars. The exception is deliberate: in a spec/scan table the user is hunting FOR the label, so there the label is emphasized instead (p.51)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count literal `Label: Value` prefixes on one card/panel. If ", .val .hierLabelValueFieldsMin 0 [.sep "≥", .num 0], .text " fields use the equal-weight `Label: Value` pattern, each must take one of the three fixes (drop / fold-in / de-emphasize) — target ", .val .hierUnresolvedLabelPairsTarget 0 [.num 0], .text " unresolved pairs — except in a technical-spec or scan-heavy table, where the label is deliberately emphasized instead."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A profile card reads \"Name: … / Job Title: … / Email: … / Phone: …\" — four labels, four values, all at the same weight, reading like a raw DB dump; an inventory card reads \"In stock: 12\"."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Labels dropped: name bold/dark, title in a supporting color, contact lines grey — the format alone (an @ sign, a phone pattern) identifies each; \"In stock: 12\" becomes \"12 left in stock\"; a metric card keeps but shrinks/lightens its label while the big bold value leads."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-14."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — ", .val .hierLabelValueFieldsMin 0 [.sep "≥", .num 0], .text " fields on one card/panel use literal equal-weight `Label: Value` with none of the three fixes applied — the raw DB-dump profile card ", .source "*(source: Refactoring UI p.48)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "1–2", .text " unresolved equal-weight `Label: Value` pairs remain where a fix was clearly available ", .source "*(source: Refactoring UI pp.48–49)*", .text "."],
      .rung false 4 "4" [.text " — ", .val .hierUnresolvedLabelPairsTarget 0 [.num 0], .text " unresolved pairs, but the fixes are rote — every label merely shrunk even where format/context could have communicated the value alone ", .source "*(source: Refactoring UI pp.49–51)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — ", .val .hierUnresolvedLabelPairsTarget 0 [.num 0], .text " unresolved equal-weight pairs AND in every kept pair (outside scan tables) the value carries more visual weight than its label ", .source "*(source: Refactoring UI pp.48, 51 heart-rate card)*", .text "."],
      .rung false 6 "6" [.text " — + no label dropped where the bare value is ambiguous without it — every drop is licensed by format/context (an @ sign, a phone pattern) ", .source "*(source: Refactoring UI p.49)*", .text "."],
      .rung false 7 "7" [.text " — fixes matched to context in preference order: drop where format identifies, fold into a phrase (\"", .num .example "12", .text " left in stock\") where phraseable, de-emphasize only otherwise ", .source "*(source: Refactoring UI pp.49–51)*", .text "."],
      .rung false 8 "8" [.text " — + the exception handled: dense scan-heavy/spec views deliberately EMPHASIZE the label instead — zero view-type mismatches ", .source "*(source: Refactoring UI p.51)*", .text "."],
      .rung false 9 "9" [.text " — the treatment consistent across every card/panel on the surface, not just the inspected one `[derived: Refactoring UI pp.", .num .source "48–51", .text "]`."],
      .rung false 10 "10" [.text " — the ✓ variety in full: each field gets the RIGHT one of the three fixes, never a rote default, with scan-context inversion where due ", .source "*(source: Refactoring UI pp.49–51)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (Refactoring UI: strong \"designed vs DB dump\" signal, but narrower in scope than hierarchy/spacing)."] } ]
  gap := [""]
}

def HIER_5 : Rule := {
  id := .HIER_5
  title := "Visual hierarchy ≠ semantic hierarchy"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " An `", .num .marker "<h1>", .text "` need not be visually huge; section titles often act as small supportive labels while the content stars — and the page's most prominent text must be the content identifier, not chrome."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.55 Mechanism: browsers assign progressively smaller defaults h1→h6, tempting developers to over-size a title merely because of its tag. Don't Make Me Think supplies the complementary constraint: the page name must frame the page's unique content and match what the user clicked (Ch.6) — prominence goes to what identifies the content, not to structural chrome."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For any page-section heading, measure its rendered font-size against the LARGEST font-size used in the content it introduces. A heading larger than the content's largest element purely because of its semantic tag (not a deliberate hierarchy decision) = flag; a label-class `", .num .marker "<h1>", .text "` typically renders at or below body size (the book's own ", .num .example "24px→16px", .text " case) while keeping the tag for accessibility/SEO. A working screen opens on its facts `[derived]`: a welcome line, a headline sentence, a slogan, a motivational subheading or a summary banner with large numbers set above the content is chrome. A slogan, a motivational subheading and a summary banner with large numbers fail this test at any size; a welcome line or a headline sentence fails it at display size (beyond the ONE large item that ", .ref .TYPE_1, .text " allows per app screen)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An account-settings page marks \"Manage Account\" as `<h1>` and lets the browser default apply 24px bold — dwarfing the tabs and form fields beneath, even though it's really just a page label, not the content. A dashboard that opens on a 40px welcome sentence above its tiles."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The same `<h1>Manage Account</h1>` restyled to 16px — semantics intact for accessibility, but visually a supportive label; the tab bar and form content carry the page's actual visual weight. The dashboard opens on its figures and pictures; the page name is a 16px label."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-15."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — a section heading renders larger than the largest element of the content it introduces purely by tag default, dwarfing the content — and/or chrome (nav item, section label, app name, a welcome line) is the page's most prominent text ", .source "*(source: Refactoring UI p.55, the 24px \"Manage Account\" ✗; Don't Make Me Think Ch.6)*", .text "."],
      .rung false 2 "2" [.text " — heading mildly oversized by default (e.g. ", .num .example "20px over 18px", .text " content) — one flagged heading ", .source "*(source: Refactoring UI p.55)*", .text "."],
      .rung false 4 "4" [.text " — no heading out-sizes its content, but the sizing reads accidental — no supportive \"label\" treatment (color/weight cue) anywhere ", .source "*(source: Refactoring UI p.55)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — zero headings sized by tag default above their content AND the page's visually most prominent text is the content identifier or primary datum, not chrome ", .source "*(source: Refactoring UI p.55; Don't Make Me Think Ch.6 page-name framing)*", .text "."],
      .rung false 6 "6" [.text " — ≥half of label-like headings carry a deliberate supportive treatment (smaller/lighter; capitals are not the cue, see ", .ref .HIER_12, .text ") ", .source "*(source: Refactoring UI p.55)*", .text "."],
      .rung false 7 "7" [.text " — ALL label-like headings deliberately restyled small/supportive (the book's ", .num .example "24px→16px", .text " case) while the content beneath carries the visual weight ", .source "*(source: Refactoring UI p.55)*", .text "."],
      .rung false 8 "8–9" [.text " — + semantic tags kept and correctly ordered (", .num .marker "h1→h6", .text ") with visual size set fully independently — no tag stripped/swapped to a div to shrink visuals, no tag chosen for its default size ", .source "*(source: Refactoring UI p.55)*", .text "."],
      .rung false 10 "10" [.text " — the ✓ fix exactly: semantics intact for accessibility/SEO, visual hierarchy fully decoupled and set only where the actual hierarchy needs it, across the whole page ", .source "*(source: Refactoring UI p.55)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (Refactoring UI rates it low-med: a narrow, single-pattern failure, easy to spot; rounded low as the least load-bearing of the cluster)."] } ]
  gap := [""]
}

def HIER_6 : Rule := {
  id := .HIER_6
  title := "Balance weight and contrast (ink control)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Bold elements feel emphasized because they carry more \"ink\"; de-emphasize a heavy element by lowering contrast, not shrinking it; strengthen a faint thin element by widening it, not darkening it."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.56 — measured concretely: a bold \"A\" covers ~90px² vs ~50px² for the same regular-weight glyph. Consequence for icons, p.57 Borders escape the harsh/invisible dichotomy the same way in reverse: the book's fix keeps the soft color but widens 1px→2px rather than darkening (pp.58–59)."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Icon-beside-label: an icon that carries more ink than its label (a solid or filled icon) must have a color-contrast ratio against the background LOWER than the adjacent label's when the label is the primary element; an outline icon at the stroke of ", .ref .CRAFT_13, .text " may share the colour of its text `[derived]`. Border fixes: prefer widening (", .val .hierBorderWiden 0 [.num 0, .sep "px→", .num 1, .sep "px"], .text ") over darkening the HSL lightness by more than ", .val .hierBorderLightnessStepMax 0 [.sep "~", .num 0], .text " points in one step. The grey that the book gives an icon, here and in the rungs below, is its own example of that lower contrast `[derived]`: on an app screen such an icon sits one grey tier lighter than its label (", .ref .CRAFT_13, .text "), never under the floor of ", .ref .COLOR_6, .text " for a mark that carries meaning."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A sidebar nav uses solid near-black icons next to lighter nav-label text — the heavy icons out-compete the labels they support; a card border flips between too dark (harsh) and too light (nearly invisible), neither working."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Icons lightened to grey while the labels keep the dark color — the text now reads as primary; the border stays at its soft color but widens to 2px, gaining presence without harshness."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-16."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — icons render darker/heavier than the labels they support (near-black icon beside lighter text), and/or a border sits at an unresolved extreme — harsh near-text contrast or near-invisible ", .source "*(source: Refactoring UI pp.56–59, the hsl(212,20%,13%) sidebar-icon ✗)*", .text "."],
      .rung false 2 "2" [.text " — correction attempted but overshot/undershot: icon lightened too little, or a border darkened rather than widened ", .source "*(source: Refactoring UI pp.57–59)*", .text "."],
      .rung false 4 "4" [.text " — mixed: some icon rows sit below their labels' contrast and/or some borders widened, but at least one icon–label pair or border remains unbalanced ", .source "*(source: Refactoring UI p.57)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — everywhere a label is primary, a supporting icon that carries more ink than the label has a contrast ratio against the background LOWER than the label's (an outline icon at the stroke of ", .ref .CRAFT_13, .text " may share the colour of its text `[derived]`); no structural border at either extreme ", .source "*(source: Refactoring UI p.57)*", .text "."],
      .rung false 6 "6" [.text " — + de-emphasis done only by lowering contrast/softening color, never by shrinking below legible/tappable size ", .source "*(source: Refactoring UI p.57 \"lower the contrast of the icon\")*", .text "."],
      .rung false 7 "7" [.text " — + faint borders/thin strokes strengthened by WIDENING (", .val .hierBorderWiden 0 [.num 0, .sep "px→", .num 1, .sep "px"], .text ") at the same soft color, never by darkening more than ", .val .hierBorderLightnessStepMax 0 [.sep "~", .num 0], .text " HSL lightness points in one step ", .source "*(source: Refactoring UI pp.58–59)*", .text "."],
      .rung false 8 "8–9" [.text " — + ink proportionality holds everywhere: no supporting element (meta text, divider, timestamp, badge) carries more \"ink\" (bolder/darker/heavier) than the primary element it accompanies ", .source "*(source: Refactoring UI p.56 surface-area mechanism, the 90px² vs 50px² glyph)*", .text "."],
      .rung false 10 "10" [.text " — the ✓ standard precisely (icon hsl(", .num .rung "212,20%,68%", .text ") vs dark label, on an app screen the grey tier that the test names `[derived]`; border ", .val .hierBorderWiden 0 [.num 0, .sep "px→", .num 1, .sep "px"], .text " held at its soft color) — every weight/contrast decision in the view intentional and balanced ", .source "*(source: Refactoring UI pp.56–59)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (Refactoring UI rates it low-med: a refinement-level fix, mattering most in icon-heavy or bordered-list UIs)."] } ]
  gap := [""]
}

def HIER_7 : Rule := {
  id := .HIER_7
  title := "Reserve distinctiveness for the one thing that matters (Von Restorff)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The one visually different item in a uniform set is the one noticed and remembered; spend difference on the single most important action/fact, and compensate mid-list burial with distinctiveness."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX, p.93, from von Restorff's 1933 isolation-paradigm study. Its confirm-modal case: emphasising the destructive action guides users who mean to delete and protects those who do not reinforced \"for extra safety\" by a warning icon in the modal's header (p.97)."],
      .bullet [.text "Universal Principles, p.254. Serial-position twin, p.220, p.221; a critical mid-list item therefore needs isolation-effect compensation."],
      .plain [],
      .plain [.text "Mechanism: distinctiveness both attracts intenders to the right target and protects everyone else from mis-selection — one lever, two safety effects."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Confirm dialogs: destructive vs safe buttons must differ on ", .val .hierChannelsDifferMin 0 [.sep "≥", .num 0], .text " visual channel (color saturation, fill vs outline, icon presence); script check — identical computed `background-color` AND `font-weight` on both action buttons = fail. (b) Lists/menus of ", .val .hierLongListItemsMin 0 [.sep "≥", .num 0], .text " items: the single most consequential item sits at position ", .val .hierConsequentialItemPosition 0 [.num 0], .text " or last, not positions ", .val .hierBuriedPositions 0 [.num 0, .sep " through (n−", .num 1, .sep ")"], .text "; if it must sit mid-list, a von Restorff–style distinct treatment (danger block, distinct color) must compensate."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A \"Delete Account?\" modal renders \"Cancel\" and \"Delete\" as twin grey outline buttons, same size, same color; a 12-item settings menu buries \"Permanently delete all data\" at position 7, styled identically to the 11 routine options around it."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Neutral outlined Cancel beside a solid-red Delete with a warning-triangle icon in the modal header; the destructive setting moves to the end of the list or stays mid-list inside a visually distinct danger-red block."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-08, UP-06."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — a destructive-confirm dialog renders both actions visually identical (same computed `background-color` AND `font-weight`), and/or the single most consequential item of a ", .val .hierLongListItemsMin 0 [.sep "≥", .num 0], .text "-item list sits dead-mid-list styled identically to its neighbors ", .source "*(source: Laws of UX p.93/97, the twin-grey \"Delete Account?\" ✗; Universal Principles p.220 serial position)*", .text "."],
      .rung false 1 "1" [.text " — one visual channel differs but is not clearly perceptible at a glance (barely different shade) ", .source "*(source: Laws of UX p.93)*", .text "."],
      .rung false 3 "3–4" [.text " — the action buttons differ clearly on exactly ", .num .rung "1", .text " channel (script check on computed styles passes), but a consequential mid-list item still lacks end-position or compensating treatment ", .source "*(source: Laws of UX p.97; Universal Principles pp.220–221)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — every confirm dialog's opposing actions differ on ", .val .hierChannelsDifferMin 0 [.sep "≥", .num 0], .text " clearly perceptible channel (color saturation, fill vs outline, icon) AND every most-consequential item in a ", .val .hierLongListItemsMin 0 [.sep "≥", .num 0], .text "-item list sits at position ", .val .hierConsequentialItemPosition 0 [.num 0], .text "/last or carries a von Restorff–style compensating treatment ", .source "*(source: Laws of UX p.97; Universal Principles pp.220–221, the 1–4% ballot effect)*", .text "."],
      .rung false 6 "6" [.text " — + at most ONE item per uniform set carries the isolation treatment — distinctiveness not duplicated within a set ", .source "*(source: Universal Principles p.254 \"difference in context\"; Laws of UX p.93)*", .text "."],
      .rung false 7 "7" [.text " — + the differentiation signals risk semantics — the recognizable danger convention (red/warning), not an arbitrary color difference ", .source "*(source: Laws of UX p.97)*", .text "."],
      .rung false 8 "8" [.text " — + placement matches convention for the item's semantics (danger options at the end, primary defaults first) ", .source "*(source: Universal Principles p.220–221)*", .text "."],
      .rung false 9 "9" [.text " — + the isolated element is verified to be the screen's genuinely most consequential action/fact — distinctiveness never spent on a routine element while a consequential one stays uniform ", .source "*(source: Universal Principles p.254; Laws of UX p.97 two-safety-effects mechanism)*", .text "."],
      .rung false 10 "10" [.text " — the ✓ standard across the product: neutral outlined Cancel vs solid-red Delete with warning icon in the header, applied consistently to EVERY destructive dialog; position AND isolation both correct everywhere ", .source "*(source: Laws of UX p.97 Fig 8-1; Universal Principles pp.220–221, 254)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (Laws of UX: high — prevents a specific, high-cost error class and is script-testable; Universal Principles rates its Von Restorff/Serial Position entries med — the majority-load-bearing safety framing wins, disagreement noted)."] } ]
  gap := [""]
}

def HIER_8 : Rule := {
  id := .HIER_8
  title := "Emphasis overuse cancels itself"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " When many elements compete via bold/color/badges, none stands out — emphasis becomes noise, and over-styled elements start reading as ads. The budget is kept by a count `[derived]`: before a screen is written, the items that may carry emphasis are listed (one leading element, which leads by size, weight and place and stays in ink, one filled action, the states that ask for an act, the current selection, the one mark of data that asks for an act); every other item is written in ink and grey (the marks of a chart take one data hue only where the design record picks the Data colour setting of ", .ref .DATA_11, .text "); at read-back the texts in a strong colour are counted per window against the bound of ", .ref .COLOR_3, .text ". One means per item `[derived]`: an item that must stand out among its peers gets ONE added means, a size, a weight, a colour, a fill, a border or a shadow: among peers of one role the means is never a size (", .ref .TYPE_1, .text "), and a shadow always counts as a means (with no look named, ", .ref .DEPTH_3, .text " also keeps a card at rest free of a shadow); a large figure is in ink; a text in colour is not also heavy and on a fill. Not counted: the look that a control has by its kind (the fill of the one primary button, the border of an input), the edge that the picked look gives every card, the size and weight that a text has by its role (", .ref .TYPE_1, .text "), the second channel that a state colour owes (its icon or its word: ", .ref .COLOR_7, .text "), and the state of the selected item, which is a state and not an emphasis (", .ref .NAV_5, .text ", ", .ref .TABLE_7, .text "). Counted once `[derived]`: the soft label of a state (", .ref .COLOR_6, .text "), whose pale tint and text of the same hue are one means, not a colour and a fill."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles: \"If everything is highlighted, then nothing is highlighted.\" (p.254)"],
      .bullet [.text "Laws of UX, p.104 It connects this to banner blindness (p.96) — warning that emphasised content may be mistaken for an ad if it sits in a bright box in ad-like corner placement (p.96)."],
      .bullet [.text "Don't Make Me Think, p.62"],
      .plain [],
      .plain [.text "Mechanism: emphasis works only as a difference against a quiet baseline; each additional emphasized element consumes the baseline everyone else depends on — and past the ad-convention threshold, users reflexively filter the emphasized element out entirely."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) More than ", .val .hierTopEmphasisElementsMax 0 [.sep "~", .num 0], .text " unrelated elements at the SAME top emphasis level (same saturation/size treatment) on one screen = diluted. (b) Compute emphasized-element-count / total-visible-element-count; a ratio above ", .val .hierEmphasisShareDilutionBand 0 [.sep "~", .num 0, .sep "–", .num 1, .sep "%"], .text " is self-canceling (UP's threshold); Krug's coarser bound — more than ", .val .hierEmphasisShareKrugMax 0 [.sep "~", .num 0, .sep "%"], .text " of visible elements carrying any emphasis treatment — signals over-formatting. (c) Any important element isolated in a bordered box with a bright color block in ad-like corner placement = false-banner risk regardless of count. (d) `[derived]` At most one lit or featured object per view (a highlighted card, a \"recommended\" tile), and its badge stays in quiet ink, never a second saturated colour. (e) `[derived]` Count the texts in a strong colour in one window: the bound of ", .ref .COLOR_3, .text " holds, and each such text is the one filled action, the current selection, a state that asks for an act or the one mark of data that asks for an act, the places that rule names; the leading element leads by size, weight and place, and its colour is ink. (f) `[derived]` An item that stacks two added means of emphasis (a text in colour that is also heavy and on a fill; a large figure that is also coloured; a chip in colour that also casts a shadow) = fail; the look of a control by its kind, the edge that the picked look gives every card, the size and weight of a text's role, the second channel of a state colour and the state of the selected item are not counted, and the soft label of a state (", .ref .COLOR_6, .text ") counts as one means, not as a colour and a fill."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Six saturated-orange badges (\"New!\", \"Beta\", \"Hot\", \"Updated\", \"Limited\", \"Popular\") scattered across unrelated cards; a dashboard where 9 of 12 stat tiles are bolded red because each owner independently decided their metric was \"important\" — nothing stands out anymore."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One genuine callout keeps emphasis — the single tile representing an active incident renders in red (on an app screen its mark, the word of the state in the state colour with its icon in the colour of that word: the figure stays in ink and the tile takes no tint `[derived]`) — while the other tiles and cards return to the uniform neutral style, restoring the \"different from the rest\" contrast the effect depends on."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-18."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung ">4", .text " unrelated elements share the same top emphasis level, or effectively every element carries an emphasis treatment — nothing stands out (the ", .num .example "6", .text "-orange-badges / ", .num .example "9-of-12", .text "-red-tiles state) ", .source "*(source: Laws of UX p.104; Universal Principles p.254 \"if everything is highlighted…\"; Don't Make Me Think p.62)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "3–4", .text " competing top-emphasis elements, or ", .num .rung "~50–70%", .text " of visible elements emphasized — the focal point diluted but not eliminated ", .source "*(source: Laws of UX p.104; Don't Make Me Think p.62)*", .text "."],
      .rung false 4 "4" [.text " — emphasis ratio down to ", .num .rung "~30–40%", .text " of visible elements — inside Krug's coarser over-formatting bound, borderline ", .source "*(source: Don't Make Me Think p.62)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — ", .val .hierTopEmphasisElementsMax 0 [.sep "≤", .num 0], .text " unrelated elements at the same top emphasis level AND emphasized/total ratio ", .val .hierEmphasisShareMax 0 [.sep "≤~", .num 0, .sep "%"], .text " AND no important element isolated in a bright bordered box at ad-like corner placement ", .source "*(source: Universal Principles p.254 dilution threshold; Laws of UX pp.96, 104 banner-blindness)*", .text "."],
      .rung false 6 "6" [.text " — emphasis ratio ", .num .rung "≤~15%", .text " — the strict edge of the book's own dilution band ", .source "*(source: Universal Principles p.254)*", .text "."],
      .rung false 7 "7" [.text " — + the emphasized element(s) verified to be the genuinely most user/business-relevant items on the screen — emphasis purposeful, not incidental ", .source "*(source: Laws of UX p.104; Universal Principles p.254)*", .text "."],
      .rung false 8 "8" [.text " — + a quiet uniform neutral baseline exists: no two saturated treatments without a semantic difference between them ", .source "*(source: Don't Make Me Think p.62 \"tough decisions\"; Laws of UX p.104)*", .text "."],
      .rung false 9 "9" [.text " — at most ONE element on screen carries a saturated/alarm-class treatment, everything else neutral ", .source "*(source: Laws of UX p.104 ✓ dashboard)*", .text "."],
      .rung false 10 "10" [.text " — that single isolated element marks a genuine anomaly/incident — the book's own single-red-tile standard, restoring true \"differs from the rest\" contrast ", .source "*(source: Universal Principles p.254; Laws of UX p.104)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (Laws of UX med, Universal Principles med, Krug med — unanimous; complements ", .ref .HIER_7, .text "'s quality discipline as the count discipline)."] } ]
  gap := [""]
}

def HIER_9 : Rule := {
  id := .HIER_9
  title := "Weight choices to guide decisions"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " When many peer options must coexist, add explicit relative-importance signals (recommended/default/popular), never a flat unweighted list."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX: Netflix found its customers needed an average of 18 minutes to find something to watch due to option overload, and introduced \"Trending Now\" and \"Popular on Netflix\" as ways to give weight to some options through the social proof that others enjoyed them (p.45)."],
      .bullet [.text "Universal Principles (Nudge), p.170 The default must be the option that \"does the most good and least harm\" for the majority (p.170) — the pension-enrollment case shows a default flip alone changing savings rates \"dramatically\" while employees stay free to join, change plans or not join."],
      .plain [],
      .plain [.text "Mechanism: weighting converts an O(n) evaluation of peers into a short ranked shortlist; the default/recommendation carries the majority down the least-resistance path without restricting anyone's options."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " A set of ", .val .hierPeerOptionsMin 0 [.sep "≥", .num 0], .text " peer options must carry ", .val .hierPriorityMarkersMin 0 [.sep "≥", .num 0], .text " visually distinct priority marker (a \"recommended\"/\"popular\"/\"trending\" badge, ranking-by-popularity order, or a highlighted default) distinguishable from all siblings. Companion default-check: any pre-selected option must be the one doing the most good and least harm for the majority of users — not the one cheapest for the business."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 20 identically-styled options in arbitrary (release-date) order, zero weighting or recommendation signal anywhere; a settings screen whose every data-sharing toggle defaults ON for the business's benefit."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A ranked \"Popular\" row plus a badge on the recommended pick, siblings staying quiet; defaults set to the user-favorable option with opt-in left fully open."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-09."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — a set of ", .val .hierPeerOptionsMin 0 [.sep "≥", .num 0], .text " peer options carries zero weighting signal anywhere (arbitrary order, identical styling) and/or pre-selected defaults are set for business benefit (e.g. all data-sharing toggles ON) ", .source "*(source: Laws of UX p.45, the 20-titles-release-order ✗; Universal Principles p.170 Nudge)*", .text "."],
      .rung false 2 "2" [.text " — a signal exists but is buried, inconsistent, or covers a tiny fraction of a much larger set (one small badge on a ", .num .example "50", .text "-item list); defaults mixed user/business with no policy ", .source "*(source: Laws of UX p.45; Universal Principles p.170)*", .text "."],
      .rung false 4 "4" [.text " — one clearly visible weighting signal present, but pre-selected defaults not verifiably user-favorable ", .source "*(source: Laws of UX p.45)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — ", .val .hierPriorityMarkersMin 0 [.sep "≥", .num 0], .text " clearly visible priority marker (recommended/popular badge, popularity-rank order, or highlighted default) distinguishable from all siblings AND every pre-selected default is the option doing the most good/least harm for the majority ", .source "*(source: Laws of UX p.45; Universal Principles p.170)*", .text "."],
      .rung false 6 "6" [.text " — + the marker applied to ", .num .rung "≤~20%", .text " of the options so it still ranks — priority styling not repeated into meaninglessness `[derived: Laws of UX p.", .num .source "45", .text " curation mechanism]`."],
      .rung false 7 "7" [.text " — + changing or opting out of the default/recommendation is one visible step from the option itself — \"free to join, change plans, or not join\" ", .source "*(source: Universal Principles p.170)*", .text "."],
      .rung false 8 "8–9" [.text " — multiple complementary weighting signals (e.g. a ranked row AND a badge on top items) consistently applied across the option set ", .source "*(source: Laws of UX p.45)*", .text "."],
      .rung false 10 "10" [.text " — the ✓ Netflix + pension-default standard: mutually-reinforcing curation signals converting the flat list into a ranked shortlist, with defaults measurably improving user outcomes while leaving full freedom intact ", .source "*(source: Laws of UX p.45; Universal Principles p.170)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface (small option sets with no defaults)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (Laws of UX: med — load-bearing only for large-catalog contexts; Universal Principles rates Nudge high for the defaults-ethics half — the catalog-weighting core is the majority framing, disagreement noted)."] } ]
  gap := [""]
}

def HIER_10 : Rule := {
  id := .HIER_10
  title := "Attention devices match the product's tone"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Draw attention via contrast proportionally to the app's declared personality; a calm tool must not use jarring devices, and a critical alert must not whisper."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "About Face, Ch17, p.422 a loud attention-grabber in a serene app breaks the promise the app made (p.423)"],
      .bullet [.text "Don't Make Me Think supplies the inverse calibration, p.109"],
      .plain [],
      .plain [.text "Mechanism: attention devices spend the product's tonal credibility — disproportion in either direction (jarring device in a calm product, whispered critical alert) breaks the experience promise or under-communicates real severity; and designers systematically over-estimate how loud their own cues read."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Inventory every attention-drawing device (badge, animation, color flash, sound) and cross-check its intensity (motion amplitude, saturation, sound level) against the product's documented tone/brand keywords (\"calm,\" \"professional,\" \"playful\"); flag disproportion in EITHER direction — too jarring for the declared tone, or too subtle for a genuine safety/critical alert. Severity mapping check: a routine state and a critical state sharing the same device intensity = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A meditation app branded \"calm, serene\" uses a bright red rapidly-blinking badge and a harsh alarm for a routine \"time for your session\" reminder; the same product renders a genuinely critical alert in quiet grey."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Routine states stay quiet (a soft single-pulse and gentle chime at most); the one critical state gets a single strong multi-channel cue — proportional to real severity, and consistent with the product's stated tone everywhere else."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (checklist principle)."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — a maximally jarring device (blink/klaxon-class: rapid blink, looping alarm, saturated flashing) fires for a routine state in a declared-calm product, and/or a genuine critical alert renders at quiet/routine intensity (grey whisper) ", .source "*(source: About Face Ch17 pp.422–423, the blink tag and the klaxon-in-a-serene-app case)*", .text "."],
      .rung false 2 "2" [.text " — a device somewhat mismatched to the declared tone (slightly too energetic for a calm brand) but not maximally jarring ", .source "*(source: About Face p.423)*", .text "."],
      .rung false 4 "4" [.text " — exactly one mismatched device remains; all others proportional to the documented tone keywords `[derived: About Face p.", .num .source "423", .text "]`."],
      .rung false 5 "5 — THRESHOLD" [.text " — every attention device's intensity (motion amplitude, saturation, sound level) matches the product's documented tone keywords — zero mismatches in either direction ", .source "*(source: About Face pp.422–423)*", .text "."],
      .rung false 6 "6" [.text " — + routine and critical states use device intensities that differ on ", .num .rung "≥1", .text " channel — severity begins to map onto intensity ", .source "*(source: About Face p.423)*", .text "."],
      .rung false 7 "7" [.text " — routine and critical differ on ", .num .rung "≥2", .text " channels (motion, color, sound), and no routine/frequent state uses any blink/alarm/flash-class device ", .source "*(source: About Face pp.422–423)*", .text "."],
      .rung false 8 "8–9" [.text " — + every genuine safety/critical alert uses a strong multi-channel cue — never whispered; cue strength set knowing designers under-estimate needed prominence (\"make it twice as prominent\") ", .source "*(source: About Face p.423; Don't Make Me Think p.109)*", .text "."],
      .rung false 10 "10" [.text " — attention precisely calibrated to tone AND importance everywhere: routine = soft single-pulse/gentle chime at most, the one critical state = a single strong multi-channel cue, distinguishable without breaking the brand promise ", .source "*(source: About Face pp.422–423 ✓ calibration)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no attention-drawing devices on the surface, or no documented tone to check against."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (About Face rates it low-med: tone-dependent and only assessable when tone keywords are documented; rounded low)."] } ]
  gap := [""]
}

def HIER_11 : Rule := {
  id := .HIER_11
  title := "Focal order and visual flow"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Set up few strong focal points and implied lines so the eye reads the screen in the intended ", .num .marker "1-2-3", .text " order; the CTA sits at the end of the reading path, never before the content that motivates it."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Designing Interfaces, p.221, p.222. Alignment builds the path, p.220; the older Uber home page's hero (p.221)."],
      .bullet [.text "Don't Make Me Think: without hierarchy users fall back on slowly scanning the page for telling words (p.58) — the flow either preprocesses the page or the user word-scans."],
      .plain [],
      .plain [.text "Mechanism: the eye moves focal-point-to-focal-point from strongest to weakest along implied lines; the designer either scripts that sequence so it ends at the intended action, or competing focal points fragment it and the narrative never completes."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) Count distinct high-contrast/high-saturation focal points outside the intended reading path: ", .val .hierFocalPointsOutsidePathMax 0 [.sep ">", .num 0], .text " = flow defect. (b) Trace the implied line formed by aligned edges (and any photo subject's gaze direction) from the entry point: it must terminate at the intended next action, not run off-page or dead-end at a decorative element. (c) The CTA sits after the content that motivates it, at the natural reading-order endpoint — a CTA placed before or beside unread content is a flow failure. (d) One honest squint yields a stable ", .num .marker "1-2-3", .text " focal order; no discernible order = failed hierarchy."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A landing page has a saturated-red \"Sale\" badge, a bright yellow trust-seal, and an orange CTA all fighting simultaneously; the CTA sits above the value-proposition copy it depends on; the hero photo's subject gazes off-frame away from the headline, pulling the eye off the conversion path."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One dominant accent is reserved for the CTA, placed immediately after the copy that motivates it; aligned edges and the hero subject's gaze form implied lines leading INTO the reading path, which terminates on the CTA."] },
    { kind := .crop, label := "Crop.",
      head := [.text " DI-07, DI-08, DI-02."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — ", .val .hierFocalPointsOutsidePathMax 0 [.sep ">", .num 0], .text " competing high-saturation focal points outside the intended path and/or the CTA placed before the copy that motivates it; the implied line runs off-page or dead-ends at a decorative element; no discernible squint order — the user is reduced to word-scanning ", .source "*(source: Designing Interfaces pp.221–222, the multi-badge landing ✗; Don't Make Me Think p.58)*", .text "."],
      .rung false 2 "2" [.text " — focal-point count controlled (", .val .hierFocalPointsOutsidePathMax 0 [.sep "≤", .num 0], .text ") but reading order violated on one axis — the CTA still precedes or sits beside its motivating copy ", .source "*(source: Designing Interfaces p.222)*", .text "."],
      .rung false 3 "3" [.text " — an implied line exists but terminates at a neutral/empty area — it doesn't mislead, but doesn't route either ", .source "*(source: Designing Interfaces p.220)*", .text "."],
      .rung false 5 "5 — THRESHOLD" [.text " — ", .val .hierFocalPointsOutsidePathMax 0 [.sep "≤", .num 0], .text " strong focal points outside the intended reading path AND the primary CTA sits after the content that motivates it, at the natural reading-order endpoint ", .source "*(source: Designing Interfaces pp.221–222)*", .text "."],
      .rung false 6 "6" [.text " — + the implied line formed by aligned edges (and any photo subject's gaze) traces from the entry point to the intended next action ", .source "*(source: Designing Interfaces pp.220–221)*", .text "."],
      .rung false 7 "7" [.text " — + the single dominant accent color is reserved for the primary CTA — zero accent on decoration; on an app screen the accent stands on the places that ", .ref .COLOR_3, .text " names, and on no other `[derived]` ", .source "*(source: Designing Interfaces p.221 \"only a few\" focal points)*", .text "."],
      .rung false 8 "8" [.text " — ", .num .rung "≤1", .text " focal point outside the path AND one honest squint yields the same stable first–second–third order on repeat ", .source "*(source: Designing Interfaces p.221; Don't Make Me Think p.58)*", .text "."],
      .rung false 9 "9" [.text " — multiple aligned elements (headline, subhead, CTA) reinforce ONE continuous uninterrupted line; closure/whitespace shapes used deliberately ", .source "*(source: Designing Interfaces pp.220–222 \"arrange the critical pieces… along a continuous line\")*", .text "."],
      .rung false 10 "10" [.text " — the full subconscious-guidance chain of the book's Uber hero (Fig ", .num .source "4-16/4-18", .text "): gaze + alignment + whitespace cooperate to route the eye through every important element in order, terminating exactly on the CTA, with zero competing distractions ", .source "*(source: Designing Interfaces pp.221–222)*", .text "."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (Designing Interfaces: high — the payoff principle for the whole visual-hierarchy cluster; Krug's flow framing concurs)."] } ]
  gap := [""]
}

def HIER_12 : Rule := {
  id := .HIER_12
  title := "A heading stands alone: no small label above it [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " No small label (a kicker) is set above a heading by habit; a line above a heading stays only when it carries a fact the heading does not."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; feedback from the person who picked the look named it, and two quotes of this file entail it:"],
      lines := [
      .bullet [.text "Refactoring UI, quoted under ", .ref .HIER_5, .text ", p.55 Mechanism: the title already is the label of its section; a second label above it labels the label, and the content waits behind two lines of chrome."],
      .bullet [.text "Universal Principles, quoted under ", .ref .HIER_8, .text ": \"If everything is highlighted, then nothing is highlighted.\" (p.254) Mechanism: a small tracked line above every heading is an emphasis device spent on each section alike; repeated, it marks nothing."],
      .bullet [.text "Convergence: a kicker over every heading is one of the marks of generated design; it adds a line and no fact."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count the headings that carry a smaller line of text directly above them. Each such line must hold a fact the heading lacks (a date, a count, a state, the parent it belongs to). A category word above a heading that already names the section (e.g. \"OVERVIEW\" over \"Stock\") = fail. Three or more headings on one screen each with a kicker = the habit, fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"OVERVIEW\" in tracked capitals above \"Stock\"; \"ACTIVITY\" above \"Recent changes\"; every card on the screen opens with the same two-line head."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The heading alone: \"Stock\". Where a line above is kept, it carries a fact: \"Updated 14:02\" above a report title."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10)",
      lines := [
      .rung false 0 "0" [.text " — three or more headings on one screen each carry a kicker that repeats or generalises the heading `[derived]`."],
      .rung false 2 "2" [.text " — one or two such kickers remain `[derived]`."],
      .rung false 4 "4" [.text " — no kicker repeats its heading, but a line above a heading still carries no fact the heading lacks `[derived]`."],
      .rung false 5 "5 — THRESHOLD" [.text " — zero kickers by habit: every line set above a heading carries a fact the heading lacks ", .source "*(source: Refactoring UI p.55 titles as supportive content)*", .text " `[derived]`."],
      .rung false 6 "6" [.text " — + such a line is quieter than its heading (smaller, lighter), never in capitals as an emphasis cue ", .source "*(source: Universal Principles p.254)*", .text " `[derived]`."],
      .rung false 7 "7" [.text " — + at most one heading per view carries a line above it `[derived]`."],
      .rung false 8 "8–9" [.text " — + headings are short names of their sections, with no number set before them unless the order carries information (", .ref .COPY_6, .text ") `[derived]`."],
      .rung false 10 "10" [.text " — every heading on the surface stands alone or under one fact-carrying line; nothing above a heading is decoration `[derived]`."],
      .plain [],
      .plain [.text "Score = highest rung whose condition AND all rungs below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (derived principle with no direct expert weight line; seeded by ", .ref .HIER_8, .text ", med: one more emphasis device spent on nothing)."] } ]
  gap := [""]
}

def HIER_13 : Rule := {
  id := .HIER_13
  title := "A block title carries its scope beside it [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The title of a block is followed, on the same line, by its scope in paler and lighter text: the period, the place, the part or the unit. The title names the thing, the scope says which part of it is shown."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " No book states it; a count and its mechanism:"],
      lines := [
      .bullet [.text "Counted blind `[derived]`: ", .num .source "4", .text " of ", .num .source "5", .text " dashboards picked by one demanding person, against ", .num .source "1", .text " of ", .num .source "40", .text " others."],
      .bullet [.text "Mechanism: a figure means nothing without its range. A range that stands only in a filter at the top of the page is missed, and a second line under the title costs height in every block."]] },
    { kind := .test, label := "Objective test.",
      head := [.text " Cover the filters. From the title line alone, say for each block with figures, a chart or a list which period, place or part it shows. A block whose scope cannot be told = fail. The scope stands beside the heading and never inside it, in the second text grey, at the size of the body text or one step under. A block that shows all there is needs none. It is no small label above the heading (", .ref .HIER_12, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Revenue\" over a chart, with its period in a filter at the other end of the page."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " \"Revenue\" in strong ink, then \"last twelve weeks, all shops\" in grey on the same line."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " a figure or a chart whose period or part cannot be told `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " every block tells its scope on its title line, or shows all there is `[derived]`."],
      .rung false 10 "10 — ✓" [.text " the scope follows the filter at once, and the same words stand in the export and in the note at the pointer `[derived]`."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2): on every overview and analysis."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "hierarchy-and-focal-order.md"
  blocks := [prose1, .rule HIER_1, .rule HIER_2, .rule HIER_3, .rule HIER_4, .rule HIER_5, .rule HIER_6, .rule HIER_7, .rule HIER_8, .rule HIER_9, .rule HIER_10, .rule HIER_11, .rule HIER_12, .rule HIER_13] }

end DesignRules.Lib.HierarchyAndFocalOrder
