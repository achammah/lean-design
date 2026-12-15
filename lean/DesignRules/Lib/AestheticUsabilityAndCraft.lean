import DesignRules.Basic

/-! The rule file `aesthetic-usability-and-craft.md` as source. -/

namespace DesignRules.Lib.AestheticUsabilityAndCraft
open DesignRules

def prose1 : Block := .prose [
  [.text "# Aesthetic Usability & Craft"],
  [],
  [.text "Why \"beautiful\" is a functional requirement, and what craft concretely is. Pillar 1's home doc."],
  [],
  [.text "---"],
  []
]

def CRAFT_1 : Rule := {
  id := .CRAFT_1
  title := "Beauty is load-bearing (aesthetic-usability effect)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Attractive interfaces are perceived — and in measured tests, experienced — as more usable than equally-functional plain ones; the verdict forms in ", .val .craftFirstImpressionMs 0 [.sep "~", .num 0, .sep "ms"], .text " and rarely revises; visual polish is a usability line item and a trust signal, never deferrable \"cosmetics\"."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX, p.79. The origin study — Kurosu & Kashimura (Hitachi, 1995), 26 ATM layouts, 252 raters — found apparent usability tracks apparent beauty more than real ease of use (p.81), an r=0.59 beauty↔perceived-ease correlation (Fig. 7-2, p.82). On timing, p.84. Mechanism: the visceral first impression sets a lasting usability prior that the interaction itself barely updates."],
      .bullet [.text "Universal Principles, p.20. Mechanism: aesthetics buy tolerance — users forgive an attractive design the same defects that sink a plain one."],
      .bullet [.text "Designing Interfaces (Ch.5 framing, argument-level): the \"designed vs assembled\" signal is the *repetition of a constrained visual system* (a small set of spacing increments, limited palette, consistent radii) across the whole surface — its absence reads as thrown-together and undermines trust even when the logic is correct."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Treat visual-consistency defects (mixed icon families, off-scale spacing, default-styled components) as usability findings with severity, not a \"polish later\" list; a review gating on function while deferring aesthetics indefinitely violates the effect's evidence. (", .num .marker "2", .text ") Instrument: have users rate perceived ease-of-use and attractiveness on SEPARATE scales pre-task; strong correlation (r ", .val .craftBeautyEaseCorrelation 0 [.sep "> ~", .num 0, .sep ".", .num 1], .text ") despite measured-equal task-completion times = the effect is active in your data and craft must be weighted accordingly. (", .num .marker "3", .text ") Spacing/sizing audit: sample ", .val .craftSpacingSampleMin 0 [.sep "≥", .num 0], .text " padding/margin values across a screen — clustering on a small repeated scale (", .val .craftSpacingScale 0 [.num 0, .sep "/", .num 1, .sep "/", .num 2, .sep "/", .num 3, .sep "px"], .text ") = designed; scattered ad-hoc values (", .num .example "11px, 17px, 9px", .text ") = \"assembled\", regardless of how good any single component looks."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"It technically works, ship it — visuals are non-blocking\" on a settings screen with 5 button styles, 3 icon families, and ad-hoc spacing values."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The screen held until spacing, type, and icon-family unify onto one scale — the gap logged as a usability defect on the review checklist, not a nice-to-have."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-07 (Figs. 7-1/7-2, pp.81–82 — ATM layouts + beauty/usability scatterplot), UP-17 (p.21 — Nokia covers + TiVo screens)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — an \"assembled\" screen (", .num .rung "5+", .text " button styles, uneven spacing, mixed icon families) is shipped as \"done\" purely because it functions, polish explicitly deferred ", .source "*(source: Laws of UX p.79,84 — aesthetic-usability effect, ✗ settings-screen case; Universal Principles p.20 — \"cosmetic, ship it, polish later\")*", .text "."],
      .rung false 2 "2" [.text " — visual inconsistency reduced but ", .num .rung "≥2", .text " mismatched button styles/icon families or scattered off-scale spacing values remain uncorrected ", .source "*(Laws of UX p.79 \"3\" tier)*", .text "."],
      .rung false 4 "4" [.text " — spacing mostly on-scale but ", .num .rung "≥2", .text " one-off values remain; component styling mostly unified but one style/icon-family mismatch persists ", .source "*(Refactoring UI p.20,28 — personality/scale framing; Laws of UX threshold-adjacent)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " padding/margins cluster on one small repeated scale (", .val .craftSpacingScale 0 [.num 0, .sep "/", .num 1, .sep "/", .num 2, .sep "/", .num 3, .sep "px"], .text "-style), one button style-system and one icon family throughout, and every visual-consistency defect is logged with a severity on the usability checklist rather than deferred ", .source "*(Laws of UX p.79–84 \"5–6\"; Universal Principles p.20–21)*", .text "."],
      .rung false 6 "6" [.text " — + zero browser-default-styled components sit beside custom-styled ones ", .source "*(Laws of UX p.84 \"5–6\"/\"7–8\" unified-system framing)*", .text "."],
      .rung false 7 "7" [.text " — + the visual system (spacing, type, color) is demonstrably unified across the WHOLE screen with no mismatched components ", .source "*(Laws of UX p.84 \"7–8\"; Universal Principles p.21)*", .text "."],
      .rung false 8 "8" [.text " — + the review protocol carries perceived-ease-of-use and perceived-attractiveness as two SEPARATE pre-task rating fields ", .source "*(Universal Principles p.20 \"7–8\" spot-check exercise)*", .text "."],
      .rung false 9 "9" [.text " — + a measured beauty↔perceived-ease correlation (r ", .val .craftBeautyEaseCorrelation 0 [.sep "> ~", .num 0, .sep ".", .num 1], .text ") is confirmed active in your own data despite equal completion times ", .source "*(Laws of UX p.81–82 — Kurosu & Kashimura r=0.59 study)*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the ATM-study/TiVo standard: consistent, refined, independently high-rated on both scales, and this was explicitly weighted into design prioritization ", .source "*(Laws of UX p.81–84; Universal Principles p.21 — TiVo comparison standard)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — LU and UP both weight medium (perception effect layered on other principles); DI weights its spacing-audit form high (trust-signal umbrella) — majority medium, DI dissent noted."] } ]
  gap := [""]
}

def CRAFT_2 : Rule := {
  id := .CRAFT_2
  title := "Beauty masks defects; the reviewer discounts their own delight"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Because attractive designs test as more usable even when functionally identical, polish hides real defects from users AND evaluators; verdicts must gate on measured task outcomes, with aesthetic reactions logged separately."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Laws of UX: Sonderegger & Sauer (2010) — two functionally-identical phone prototypes, one attractive, one deliberately plain; the attractive one's appearance made the attractive model faster to use (p.90). The warning, pp.90–91; keep listening to what users say secondary to watching what they do (p.91). Mechanism: the halo contaminates both self-report and evaluator judgment, so only recorded task metrics stay trustworthy."],
      .bullet [.text "Universal Principles (Performance vs Preference): measure both axes separately, in context; do not rely on what people report they have done or will do (p.180). Mechanism: preference and performance are independent measurements — one is never a proxy for the other."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Review protocol: task success/time/error recorded in fields INDEPENDENT of any \"looks good\" field, and the task metric is the gating one; a go/no-go decision citing only aesthetic praise (or only a preference survey, with no completion-time/error data) = invalid. When performance and preference diverge, surface the tradeoff explicitly rather than collapsing it. Reviewer discipline: probe the prettiest screens hardest."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " \"Participants loved the new visual design, ship it\" — zero completion-time or error-rate data recorded or reviewed."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Completion time and error count per task are the primary pass/fail metric; delight and preference are secondary logged data, collected during (not after) the task."] },
    { kind := .crop, label := "Crop.",
      head := [.text " LU-17 (Fig. 7-6, p.90 — the two identical-function phone prototypes), UP p.181 (QWERTY vs Dvorak performance/preference diagram)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the go/no-go decision cites only aesthetic praise/preference, zero completion-time or error-rate data recorded ", .source "*(source: Laws of UX p.90 — Sonderegger & Sauer warning; Universal Principles p.180 — Performance-vs-Preference \"0\")*", .text "."],
      .rung false 2 "2" [.text " — some task metrics exist somewhere but aren't treated as the gating criterion; a positive aesthetic reaction can override a measured problem in the final call ", .source "*(Laws of UX p.90 \"3\" tier)*", .text "."],
      .rung false 4 "4" [.text " — both axes recorded but co-mingled in one field, or preference is measured only post-hoc rather than during the task ", .source "*(Universal Principles p.180 \"3\" tier)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " task success/time/error is recorded in fields structurally independent of any \"looks good\" field, and task success is the stated gating metric for the go/no-go decision ", .source "*(Laws of UX p.90–91 \"5–6\"; Universal Principles p.180 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + preference/delight data is timestamped/collected DURING the task, not only after ", .source "*(Universal Principles p.180 — \"during, not just after\")*", .text "."],
      .rung false 7 "7" [.text " — + the review process structurally separates evaluator/moderator subjective impressions from measured outcomes (distinct sections/fields) ", .source "*(Laws of UX p.90–91 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + the most-polished screens carry at least as many scripted task cases as the plainest — the halo is probed hardest where it's most likely to hide defects ", .source "*(Laws of UX p.91 — \"watch what users do\"; [derived] from the masking mechanism)*", .text "."],
      .rung false 9 "9" [.text " — + where performance and preference diverge, both numbers appear side by side in the decision record with an explicit, disclosed tradeoff call ", .source "*(Universal Principles p.181 — QWERTY/Dvorak \"9–10\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ completion time and error count are the primary, SOLE gating metric across every reviewed screen/flow; aesthetic reactions are logged only as secondary, non-gating data, consistently applied ", .source "*(Laws of UX p.90–91 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no review/test artifact exists to audit — per LU, do not penalize the screen itself)."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — LU-18 medium (process discipline, audit-dependent), UP Performance-vs-Preference medium; unanimous."] } ]
  gap := [""]
}

def CRAFT_3 : Rule := {
  id := .CRAFT_3
  title := "Craft = one committed personality, applied everywhere"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Typeface voice, color temperature, border-radius convention, and copy register all telegraph a personality; pick one deliberately and apply it on every axis — mixed conventions read as unresolved decisions. Calm/harmonious/non-aggressive is itself a personality that then governs every element (", .ref .HIER_10, .text "). On an app screen the personality shows through four things only `[derived]`: the type, the palette, the density and ONE signature move (", .ref .CRAFT_6, .text "); the layout, the navigation and the controls stay the standard ones of the platform. A screen that only passes its checks has no personality yet: when a quieter version and a version that holds its direction both pass, keep the one that holds its direction."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI: A product's personality comes from a few concrete choices — typeface class, color psychology, radius, language (p.20). On radius, p.25. On copy, p.26. Mechanism: each axis independently signals a personality; when they disagree, the user reads indecision, not style."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Four-axis personality audit: (", .num .marker "1", .text ") exactly one typeface convention (serif vs rounded-sans vs neutral-sans) throughout; (", .num .marker "2", .text ") primary color matching the intended feel (blue=safe, gold=premium, pink=playful) rather than contradicting the stated brand goal; (", .num .marker "3", .text ") ONE radius convention (sharp/small/large) on ALL cards/buttons/inputs; (", .num .marker "4", .text ") one copy register (formal vs casual) across every screen, never swinging mid-flow. Any axis mixing conventions = fail. (", .num .marker "5", .text ") `[derived]` App screens: a layout grid, a navigation or a control re-invented in the name of personality = flag; the personality is found in the type, the palette, the density and one named signature move."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 16px-radius hero card, a 0px pricing table, a 4px modal in one product; \"Please provide a phone number\" (formal) on one screen, \"Sweet, thanks Steve!\" (casual) on the next; a record tool whose \"bold personality\" is a diagonal page grid and a hand-drawn dropdown."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Every card, button, and input commits to one radius scale (a box in a box follows ", .ref .SPACE_3, .text "); the register is chosen once and applied through onboarding, confirmations, and errors alike; the record tool keeps the platform's table, sidebar and controls, and its personality is one typeface, one palette, one dense rhythm and one signature move."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-32 (p.20 personality pair; pp.24–25 three-way radius comparison; pp.25–26 copy-tone pair)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — ", .num .rung "≥2 of the 4", .text " axes (typeface/color/radius/copy-tone) contradict across the product — e.g. ", .num .rung "≥3", .text " distinct border-radius conventions mixed, or copy swings formal/casual screen-to-screen with no consistent choice ", .source "*(source: Refactoring UI p.20,25–26 — personality/radius/copy framing; RU-35 \"0\")*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "2 of the 4", .text " axes are internally consistent, ", .num .rung "2", .text " are not ", .source "*(RU-35 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "3 of 4", .text " axes consistent, the ", .num .rung "4", .text "th still drifting (commonly copy tone, least visually obvious) ", .source "*(RU-35 \"5–6\" threshold-adjacent)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .craftAxesConsistent 0 [.num 0, .sep " of the ", .num 1], .text " axes (typeface/color/radius/tone) are internally consistent across the product ", .source "*(Refactoring UI p.20,24–26; RU-35 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + the still-drifting ", .num .rung "4", .text "th axis is scoped to one named role rather than mixed arbitrarily (e.g. a second typeface reserved for display-only) ", .source "*(Refactoring UI p.20 — personality-factors framing; [derived])*", .text "."],
      .rung false 7 "7" [.text " — all four axes are internally consistent across the product ", .source "*(RU-35 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + the chosen direction plausibly matches the stated brand goal (blue=safe, gold=premium, pink=playful) ", .source "*(Refactoring UI p.20; RU-35 \"7–8\")*", .text "; on an app screen it is carried by type, palette, density and one signature move, with standard layout, navigation and controls ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + copy register sampled across ", .num .rung "≥3", .text " screens including a confirmation and an error is uniform throughout ", .source "*(Refactoring UI p.26; RU-35 \"Measure\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ one radius scale everywhere (a box in a box follows ", .ref .SPACE_3, .text "), one consistent register across onboarding/confirmation/error, color and typeface both deliberately chosen and consistently applied end to end ", .source "*(Refactoring UI p.20,24–26; RU-35 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — RU-35 medium (whole-product coherence, load-bearing across screens, invisible on one); sole scoring source."] } ]
  gap := [""]
}

def CRAFT_4 : Rule := {
  id := .CRAFT_4
  title := "Systems produce polish; open-ended tuning produces drift"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Pre-commit to constrained scales (type, spacing, shadows, radii, opacity, palette) and pick FROM them by elimination (guess middle, compare neighbors, converge); design structure in greyscale first so spacing/contrast/size carry the hierarchy before color arrives; typefaces/shadows/icons come after layout settles."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.28. The elimination procedure, pp.30–31. On deferring detail, pp.12–13. Mechanism: a scale converts an unbounded aesthetic judgment into a small forced choice, so every decision is fast AND automatically consistent with every other."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Before finalizing any low-level value: (", .num .marker "1", .text ") a defined scale exists for that property — if not, defining one (e.g. ", .num .example "12/16/24/32px", .text " icon sizes) is the gap to close first; (", .num .marker "2", .text ") the final value sits ON the scale — fractional/arbitrary values on no defined scale are the open-ended-tuning tell; (", .num .marker "3", .text ") the pick followed guess-middle → compare-neighbors → converge, not pixel-by-pixel iteration; (", .num .marker "4", .text ") color/typeface/icon decisions postdate a settled greyscale structure — premature detail-work is the failure mode."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Visible iteration between three near-identical blues (#338188 / #2F7DB3 / #2D78AD) no scale contains; full color, shadows, and icons applied to a flow whose spacing hierarchy is still unresolved."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Icon size picked from 12/16/24/32 by one neighbor comparison; the flow nailed in greyscale/sketch form before any color enters."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-33 (p.28 three-blues paralysis; pp.30–31 elimination sequence; pp.12–13 greyscale mockup)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a low-level value is picked via open-ended, unconstrained tuning with no defined scale, evidenced by near-indistinguishable final candidates (the three-blues case); OR full color/shadow/icon detail is applied before the underlying layout/spacing/hierarchy is settled ", .source "*(source: Refactoring UI p.28,12–13; RU-36 \"0\")*", .text "."],
      .rung false 2 "2" [.text " — a scale exists for some properties but not the one in question, or detail-work and layout-work happen concurrently rather than sequentially ", .source "*(RU-36 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "≤1", .text " of the four scales {type, spacing, radius/shadow, color} is missing; most sampled values on-scale but ", .num .rung "1–2", .text " off ", .source "*(RU-36 threshold-adjacent; [derived] granularity)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " a defined scale exists for the property being decided ", .source "*(Refactoring UI p.28; RU-36 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + all four scales (type, spacing, radius/shadow, palette) exist, and sampled rendered values sit mostly on-scale (", .num .rung "≤2", .text " off among ", .num .rung "≥10", .text " sampled) ", .source "*(Refactoring UI p.28; RU-36 \"5–6\")*", .text "."],
      .rung false 7 "7" [.text " — + the elimination method (guess middle, compare adjacent options, converge) is visibly used, evidenced in candidate history ", .source "*(Refactoring UI p.30–31; RU-36 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + low-fidelity/greyscale-first sequencing is followed on every flow — layout/spacing/hierarchy settled before color/shadow/icon detail ", .source "*(Refactoring UI p.12–13; RU-36 \"7–8\")*", .text "."],
      .rung false 9 "9" [.text " — + all ", .num .rung "≥10", .text " sampled rendered values sit on their scale, zero near-identical off-scale variants coexisting ", .source "*(Refactoring UI p.28; [derived] from the three-blues test)*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the ", .num .example "12/16/24/32px", .text " icon-scale case picked via guess-and-compare, and a full flow resolved entirely in greyscale/sketch form before any color/icon/shadow decision ", .source "*(Refactoring UI p.30–31,12–13; RU-36 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — RU-36 low (process principle; output overlaps the scale-system principles, scored mainly on process artifacts); sole scoring source."] } ]
  gap := [""]
}

def CRAFT_5 : Rule := {
  id := .CRAFT_5
  title := "Small supercharged touches separate designed from assembled"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Icon lists instead of bullets, real pull-quote treatment and brand-colored controls — cheap, generic upgrades that inject intent without illustration skill. On a showcase page (marketing, landing) quietly decorated backgrounds join them (solid panel, gradient ", .val .craftGradientHueSpan 0 [.sep "≤~", .num 0, .sep "°"], .text " hue apart, low-contrast pattern, a corner geometric). On an app screen the fills of panels, buttons and text stay flat `[derived]`; a soft gradient is allowed there only in a product mark or an avatar and in the columns of a chart, and a working label keeps its moving shimmer while its job runs (", .ref .FEED_8, .text "), the one case apart `[derived]`. On every surface no card, row, panel or alert carries a colored border down its left or right side `[derived]`: a tinted ground, an icon or a filled label shows the same meaning. On an app screen a tint on a panel (a colour laid on its ground; a neutral step of the surface is not one) stands only for a state that asks for an act (an alert, with its icon) `[derived]`: a tile of figures has no tint, and no tint is laid on for decoration."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, p.220, p.222; gradients, on a showcase page, p.229; patterns, p.230. Mechanism: each default left unstyled reads as an un-made decision; replacing it with a branded variant is the lowest-cost signal of intent available. The two `[derived]` clauses are no book's: owner feedback named a colored border down one side of a box and a gradient fill on a panel, a button or text of a working screen as marks of a default look that nobody chose (", .ref .CRAFT_11, .text "); the book's accent-border series (pp.224–226) is not followed here."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Marketing/feature lists rendering default browser bullets = challenge; browser-default control accents (default blue checkboxes/radios) in a branded product = flag; gradient stops ", .val .craftGradientHueSpan 0 [.sep ">", .num 0, .sep "°"], .text " hue apart = clash risk, fail; background patterns exceeding low contrast behind readable text = fail. A colored border down the left or right side of a card, row, panel or alert = fail on every surface `[derived]`; a line along the top or the bottom of a card is not that mark, and it earns no credit as an upgrade; the bar that marks the current page of a navigation is a state mark, not decoration, and follows ", .ref .NAV_5, .text ". A gradient or pattern fill on a panel, a button or a text of an app screen = fail, with no exception by a picked look `[derived]`: a flat fill, weight or size does the work (the one case apart: the moving shimmer of a working label, a sign of life judged by ", .ref .FEED_8, .text "; the rungs below read \"flat\" with it). A soft gradient in a product mark, an avatar or the columns of a chart is allowed; on the columns of a chart it is one tone and it stays still `[derived]`. On an app screen a tint on a panel that marks no state asking for an act, and any tint on a tile of figures = fail `[derived]`."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Plain grey bullets on a security-feature list a padlock icon could own; default-blue checkboxes in a purple-brand product; an alert card with a 4px blue border down its left edge; a gradient-filled panel on a settings screen."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Padlock icons as bullets; checkboxes recolored brand-purple; the alert on a tinted ground with its icon; on a marketing page, a two-stop hero gradient ≤30° hue apart."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-30 (p.220 bullet/icon pairs; p.222 checkbox pair; pp.228–230 backgrounds, for showcase pages)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a generic pattern is left fully default with a near-zero-effort upgrade available and unused: plain bullets on a thematically-ownable list, or unstyled browser-default checkbox/radio accents clashing with the brand palette ", .source "*(source: Refactoring UI p.220,222; RU-37 \"0\")*", .text "; OR a colored border down the left or right side of a card, row, panel or alert ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — one technique applied inconsistently (icons on some list items but not others) ", .source "*(RU-37 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — at least one supercharge technique correctly applied, but others available in the same view are left default ", .source "*(RU-37 \"5–6\" threshold-adjacent)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " at least one supercharge technique is correctly applied — icon list, brand-colored inputs, a real pull-quote treatment, or (showcase page only) subtle background decoration — and no box carries a colored border down its left or right side ", .source "*(Refactoring UI p.220–230; RU-37 \"5–6\"; the side clause [derived])*", .text "."],
      .rung false 6 "6" [.text " — + every thematically-ownable list renders purposeful icon glyphs, and checkboxes/radios/selected states all carry a brand color ", .source "*(Refactoring UI p.220,222; RU-37 \"7–8\" partial)*", .text "."],
      .rung false 7 "7" [.text " — + multiple techniques applied consistently and tastefully across the surface ", .source "*(RU-37 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + on an app screen the fills of panels, buttons and text are flat, a soft gradient only in a mark, an avatar or the columns of a chart ", .source "*([derived])*", .text "; on a showcase page every gradient's two stops stay ", .val .craftGradientHueSpan 0 [.sep "≤~", .num 0, .sep "°"], .text " hue apart, and any repeating pattern stays low-contrast under readable text ", .source "*(Refactoring UI p.229–230; RU-37 \"7–8\")*", .text "."],
      .rung false 9 "9" [.text " — + restraint held throughout: each element carries at most one decorative technique, none stacking ", .num .rung "≥3", .text " ", .source "*([derived] from RU-37's \"executed with restraint\" framing; Refactoring UI p.220–230)*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches padlock-icon bullets and brand-purple checkboxes, flat panels, buttons and text on every app screen, a ", .val .craftGradientHueSpan 0 [.sep "≤", .num 0, .sep "°"], .text "-hue-apart gradient only where a showcase page calls for one, executed with restraint — nothing over-decorated or clashing ", .source "*(Refactoring UI p.220–230; RU-37 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — RU-37 low (pure polish layer, leveraged only once foundations score well); sole scoring source."] } ]
  gap := [""]
}

def CRAFT_6 : Rule := {
  id := .CRAFT_6
  title := "Rich elements reward attention (propositional density)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Strong design packs multiple layered meanings into few visible elements (PD = deep/surface propositions ", .val .craftPropositionalDensity 0 [.sep "> ", .num 0], .text "); an element with nothing to say beyond its literal shape is flat — density of intent, not density of stuff. On an app screen the same holds for the signature move and for facts `[derived]`: the move is named as a concrete thing (stock levels drawn as the fill of a shelf), never as a color scheme, and a fact a reader compares is also shown as a small picture of its real figure (a bar, a ring, a small chart in a tile) where the picture reads faster than the number alone."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Universal Principles, p.190. Formula: propositional density is the ratio of deep propositions to surface ones; the book scores the Obama 2008 logo itself: \"PD ≈ 10 / 3 = 3.33\" (p.191). Mechanism: layered meanings reward repeated attention, so dense elements stay interesting where literal ones exhaust in one glance."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For a focal element (logo, hero mark, key icon): enumerate surface propositions (directly perceivable features) and articulable deep propositions (meanings each feature carries), compute PD = Pd/Ps; PD ", .val .craftPropositionalDensity 0 [.sep "≤ ", .num 0], .text " on a supposedly-designed focal element = redesign candidate. App screens `[derived]`: (a) the signature move can be named in one concrete noun phrase and pointed at on the screen; a direction that shows only as a color scheme has no move yet; (b) list the facts a reader compares at a glance (a state, a share, a trend, a level): each one shown as a bare number where a small picture of the same real figure would fit = a missed proposition."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A circle-plus-initial logo: 2 surface propositions, 1 deep, PD 0.5 — says nothing beyond itself. A stock screen whose \"direction\" is a green palette, each level a bare number."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The circle doubling as a progress ring, the letterform cut to read as an arrow — Pd exceeds Ps, PD > 1. The stock screen draws each level as the fill of its shelf: the picture is the figure, the state and the move at once."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP-14 (p.191 — the worked logo scoring)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the focal element has PD ", .num .rung "≤ 0.5", .text " — more surface marks than meanings, says nothing beyond its literal content ", .source "*(source: Universal Principles p.190–191 — Propositional Density \"0\")*", .text "."],
      .rung false 2 "2" [.text " — PD ", .num .rung "≈ 1", .text " and no enumeration of deep propositions has been performed — functional but unremarkable ", .source "*(Universal Principles \"3\" tier)*", .text "."],
      .rung false 4 "4" [.text " — surface propositions enumerated but deep meanings not fully articulated for all of them; PD borderline at ", .num .rung "1", .text " ", .source "*([derived] granularity between the \"3\" and \"5–6\" bands)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " PD ", .val .craftPropositionalDensity 0 [.sep "> ", .num 0], .text " — at least one surface element carries ", .val .craftMeaningsPerElement 0 [.sep "≥", .num 0], .text " independently articulable meanings, matching the book's Apple-logo baseline (PD", .num .example "≈2", .text ") ", .source "*(Universal Principles p.190–191 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + every counted deep proposition is independently articulable in one sentence, not a stretch ", .source "*(Universal Principles p.191 \"7–8\" framing)*", .text "; on an app screen the signature move is named concretely and can be pointed at ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + PD is noticeably ", .val .craftPropositionalDensity 0 [.sep "> ", .num 0], .text " across multiple elements of the focal design, not just one ", .source "*(Universal Principles p.191 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + ", .num .rung "≥2", .text " focal/brand elements each score PD ", .val .craftPropositionalDensity 0 [.sep "> ", .num 0], .text " (breadth, not a single lucky mark) ", .source "*(Universal Principles p.191 \"7–8\"; [derived] breadth extension)*", .text "; on an app screen the facts a reader compares are shown as small pictures of real figures ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + each counted deep proposition was verified by a naive viewer not shown the author's list, not merely author-asserted ", .source "*(Universal Principles p.191 — \"Measure\": verifiable by asking a naive viewer)*", .text "."],
      .rung false 10 "10" [.text " — ✓ PD sits in the range of the book's Obama-logo case (", .num .example "≈3.33", .text ") — many deep propositions compressed into few surface marks, naive-viewer-verified ", .source "*(Universal Principles p.190–191 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no focal designed element — logo, hero mark, key icon, signature move — present, and no fact a reader compares)."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — UP Propositional Density medium; sole scoring source."] } ]
  gap := [""]
}

def CRAFT_7 : Rule := {
  id := .CRAFT_7
  title := "Restraint is not plainness (wabi-sabi vs wabi-slobby)"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Calm, spare, naturally-ordered simplicity is a legitimate refined aesthetic — but it must show evidence of CARE; emptiness that could plausibly result from not finishing the work is the named failure, not restraint. The same holds for a working screen `[derived]`: a list of a few bare values per row on white, with nothing that answers the reader's next question, is plain, not restrained; restraint there still shows real density, facts as small pictures (", .ref .CRAFT_6, .text ") and one idea of its own. To quiet a loud screen `[derived]`: fewer accents, fills and lines; every colour beside the accent muted to ", .val .craftMutedSaturationBand 0 [.num 0, .sep " to ", .num 1], .text " percent of full saturation; weights down to those of ", .ref .TYPE_1, .text "; hierarchy by weight, size and space, not by hue; fewer layers. Quiet never makes everything one size and one weight, never removes all colour, and never removes the screen's own character. A request for bolder raises one part that exists `[derived]`: no second part is raised, no colour, font, radius or shadow is added that the screen does not own, and when the part still does not lead, what competes with it is softened (", .ref .HIER_3, .text "); nothing else changes."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Universal Principles: wabi-sabi must not be construed as an untidy look (p.256). Mechanism: the viewer distinguishes restraint from neglect by evidence of care — a discernible design decision behind every apparent simplicity."] },
    { kind := .test, label := "Objective test.",
      head := [.text " For any design defended as \"minimal/restrained\": (", .num .marker "1", .text ") every element's placement traceable to a specific compositional decision (consistent negative space, deliberate palette, considered material choice); (", .num .marker "2", .text ") the could-this-just-be-unfinished test — if the same look could plausibly result from simply not finishing the work, it is wabi-slobby, fail. (", .num .marker "3", .text ") `[derived]` On a working screen: name the reader's next question after the first glance; the screen answers it in view (the trend beside the figure, the state beside the name), or it is plain. Rows of bare values with no second layer of meaning = fail (the density side of this test is ", .ref .DENS_11, .text "). A quiet screen passes only when it also shows `[derived]`: a clear first element; three tiers of text made by weight, size and grey; a second neutral layer for side bars and panels; one idea of its own. It is never answered by more colour."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Unstyled whitespace gaps and inconsistent spacing defended in review as \"restrained, wabi-sabi\" — the gaps are unfinished layout work, not composition. A stock list of five bare values per row on white, called minimal."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Deliberate, consistent negative space and a muted natural palette, visibly composed — restraint that is evidently cared for. The same stock list with each level also as a small bar, the trend beside the figure, and the one row to act on set apart."] },
    { kind := .crop, label := "Crop.",
      head := [.text " UP p.257 (Wabi Sabi House — asymmetric, unfinished materials, deliberately composed)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — large unstyled/inconsistent whitespace or minimalism is defended as \"restrained\" but traceable to unfinished work with no discernible design decision behind it — wabi-slobby ", .source "*(source: Universal Principles p.256 — Wabi-Sabi \"0\")*", .text "; OR a working screen reduced to bare values per row, with nothing that answers the reader's next question ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — some deliberate restraint is evident but inconsistently applied — a few elements clearly unfinished rather than intentionally spare ", .source "*(Universal Principles p.256 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — most placements traceable but ", .num .rung "≥1", .text " area indistinguishable from unfinished work; palette mostly defined with stray default values ", .source "*([derived] granularity between \"3\" and \"5–6\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " the apparent simplicity is traceable to specific, statable compositional decisions — every element's placement has a rationale, passing the \"could this just be unfinished?\" test in the negative ", .source "*(Universal Principles p.256–257 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + whitespace gaps repeat a consistent measure across the surface ", .source "*(Universal Principles p.256; [derived] negative-space consistency check)*", .text "."],
      .rung false 7 "7" [.text " — + colors are drawn from a defined muted/natural palette, no stray default values ", .source "*(Universal Principles p.256)*", .text "; on a working screen the reader's next question is answered in view ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + the restraint is consistent across the WHOLE surface, not just isolated areas ", .source "*(Universal Principles p.256 \"7–8\")*", .text "."],
      .rung false 9 "9" [.text " — + finishing evidence is present everywhere (styled empty areas, considered alignment, complete states) — no part of the surface could plausibly result from stopping early ", .source "*(Universal Principles p.256–257; [derived] extension of the \"could-this-be-unfinished\" test)*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the Wabi-Sabi-House standard: deliberate, cared-for simplicity/asymmetry with a muted natural palette, every placement traceable to intent ", .source "*(Universal Principles p.256–257 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no area presented/defended as minimal-restrained, and no working screen that shows bare values only). On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — UP Wabi-Sabi low (thin direct screen-craft precedent, analogical test); sole scoring source."] } ]
  gap := [""]
}

def CRAFT_8 : Rule := {
  id := .CRAFT_8
  title := "Delight rides on a working core"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Flourish, animation, and surprise are bonuses atop a learnable, effective core — never a substitute; a flourish counts as net-positive only after the core task's completion metrics are confirmed unharmed with it present. A flourish belongs to an event, not to a whole page `[derived]`: one extraordinary moment per flow, at a real event (a task done, a first result), and none that competes with a neighbor; strangeness with no purpose (an over-decorated button, a display face where a label belongs, an invented control) is not delight."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Krug, p.191. Delight is \"hard to pin down\", identified via words like \"fun, surprising, impressive, captivating, clever, and even magical\" (p.191) — explicitly secondary to the learnable/effective/efficient triad usability is defined around (p.190). Mechanism: delight is a multiplier on a working experience and worthless (or negative) applied to a broken one."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Any animation/sound/flourish investment cited as a positive: the primary task's completion rate/time measured with the flourish present vs absent (or at minimum with it present); no completion data for the flourished version = the delight investment cannot yet be credited; measured regressions = cut it regardless of praise. `[derived]` Count the flourishes of one flow: two extraordinary moments in one view, or a flourish tied to no event (decoration that plays on every load) = flag; a control whose form was invented for effect = flag (", .ref .AFFORD_2, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " An 800ms particle burst on checkout, praised in feedback, completion never measured. Every card of a dashboard animates in on each load, and the primary button is a hand-drawn blob."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The burst ships only after A/B shows no abandonment or latency-perception cost. The dashboard loads still; one short mark plays once, when the month's last invoice is paid."] },
    { kind := .crop, label := "Crop.",
      head := [.text " Krug Ch.10 (p.191 — SoundHound / Paper: delight married to genuine capability)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a flourish is cited as evidence the flow is \"great\" with zero completion-rate/drop-off measurement ever taken ", .source "*(source: Krug p.191 — #26 \"0\", the 800ms particle-burst checkout case)*", .text "."],
      .rung false 2 "2" [.text " — flourish exists, anecdotal user praise is cited, but no measurement exists and the flow's core completion is otherwise unverified ", .source "*(Krug p.191 #26 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — core task completion is known only from BEFORE the flourish landed; the flourish itself has not yet been isolated for testing ", .source "*(Krug #26 \"5–6\" threshold-adjacent; [derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " the flourish exists; core task completion is separately known to be fine, but the flourish itself was never isolated/tested ", .source "*(Krug p.191 #26 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + completion rate/time is measured WITH the flourish present, not just assumed carried over from the pre-flourish baseline ", .source "*(Krug #26; [derived] from the \"5–6\"→\"7–8\" gap)*", .text "; each flourish is tied to one event, and none competes with another in the same view ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + the flourish was tested against a no-flourish baseline (A/B or sequential); the result is roughly neutral or a minor positive ", .source "*(Krug p.191 #26 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + the comparison shows no measured abandonment or latency-perception cost ", .source "*(Krug #26 \"7–8\"/\"9–10\" boundary)*", .text "."],
      .rung false 9 "9" [.text " — + records show the core task was verified learnable/effective BEFORE the flourish was added, not concurrently ", .source "*(Krug p.190–191 — learnable/effective/efficient triad; [derived] core-first sequencing)*", .text "."],
      .rung false 10 "10" [.text " — ✓ the flourish shipped only after A/B testing confirmed no increase in abandonment/perceived latency, with a stated willingness to cut it otherwise ", .source "*(Krug p.191 #26 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no flourish/animation/surprise investment present — per Krug, most screens have none)."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — Krug #26 low (narrow applicability, flourish surfaces only); sole scoring source."] } ]
  gap := [""]
}

def CRAFT_9 : Rule := {
  id := .CRAFT_9
  title := "Assets at their intended size; defensive containment"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Never scale assets past their intended rendering size: small icons blown up ", .val .craftIconUpscaleChunky 0 [.num 0, .sep "–", .num 1, .sep "×"], .text " go chunky (redraw for the size; on a showcase page a colored container is the other way: an icon of an app screen takes no ground of its own, ", .ref .CRAFT_13, .text " `[derived]`); detailed assets shrunk to icon scale turn to mush (recapture smaller, crop a region, or draw a simplified version). User-supplied imagery gets fixed-aspect cover-cropping and a subtle inset shadow against background bleed — never intrinsic-size trust, never a clashing hard border. A logo is the real mark in its own colors `[derived]`, never a drawn look-alike, a letter in a circle or a grey box; no picture slot ships empty, grey or half-loaded; a picture is chosen by its point: a diagram when the point is how things connect, a piece of the real interface when the point is what the user sees."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI, pp.208–209, p.210; a 128px logo shrunk to favicon size \"all turns to mush\" (pp.212–213); user-uploaded images shown at their own aspect ratio can break a layout — center them in fixed containers with `background-size: cover` (pp.214–215); for background bleed, use a subtle inner shadow instead of a border, which clashes with the image colours (pp.216–217). Mechanism: every asset encodes a detail budget tuned to one rendering size; scaling in either direction breaks that budget, and user content never honored your layout's assumptions to begin with."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Icon rendered ", .val .craftIconUpscaleMax 0 [.sep "≥", .num 0, .sep "×"], .text " its source design size (source viewBox/artboard vs rendered CSS width) = flag. (", .num .marker "2", .text ") Screenshots: the smallest embedded text at rendered size must stay ", .val .craftScreenshotTextMin 0 [.sep "≥~", .num 0, .sep "px"], .text "; below = illegible, flag. (", .num .marker "3", .text ") Small icons derived by shrinking full-detail logos rather than purpose-drawn = inspect at true render size for merged detail. (", .num .marker "4", .text ") Grids of user images: fixed-aspect cover containers, never intrinsic ratios. (", .num .marker "5", .text ") Avatars near background-toned edges carry a low-opacity inset hairline (e.g. `", .num .example "inset 0 0 0 1px hsla(0,0%,0%,.1)", .text "`), not a hard colored border. (", .num .marker "6", .text ") `[derived]` Every logo on the surface is the owner's file, not redrawn and not recolored; a stand-in mark (an initial in a circle, a grey box) = fail. (", .num .marker "7", .text ") `[derived]` Zero picture slots render empty, as a grey block or half-loaded at rest. (", .num .marker "8", .text ") `[derived]` An explaining picture fits its point: connections → a diagram; what the user sees → the real interface, never an invented mock."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A 24px-designed megaphone stretched to 48px in a features row; a desktop screenshot shrunk 70% with its 16px UI font smeared to ~4px; a jagged mixed-ratio photo grid; pale avatars bleeding into a pale chat-list background; a partner strip of grey boxes beside one redrawn look-alike logo."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The small icon redrawn for 48px with thicker strokes (on a showcase page it may sit inside a 48px colored circle); a device-sized capture or a cropped full-detail region; uniform cover-cropped tiles; avatar edges defined by an invisible-against-photos inset shadow; each partner's own logo file in its own colors, every picture slot filled."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-28, RU-29 (pp.208–213 scaling comparisons; pp.214–217 cover-crop grid + inset-shadow avatars)."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — a small-drawn icon (", .num .rung "16–24px", .text ") is blown up ", .val .craftIconUpscaleChunky 0 [.num 0, .sep "–", .num 1, .sep "×"], .text " and looks chunky, OR a full-detail asset is shrunk to icon/favicon scale and turns to mush/illegible ", .source "*(source: Refactoring UI p.208–213; RU-30 \"0\")*", .text "; OR user images render at intrinsic aspect ratio in a grid producing jagged heights, or a background-toned avatar bleeds with no containment ", .source "*(Refactoring UI p.214–217; RU-31 \"0\")*", .text "; OR a stand-in sits where a real logo or picture belongs (a letter in a circle, a grey box, an empty slot) ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — a scaling issue exists but is milder (", .num .rung "~1.5×", .text " icon upscale, or screenshot text just-barely-illegible); OR a fixed image container exists but crops badly (stretches) or uses a hard, arbitrarily-colored border ", .source "*(RU-30/RU-31 \"3\")*", .text "."],
      .rung false 4 "4" [.text " — the specific asset in question is within its intended range but the broader system has no rule preventing recurrence elsewhere; images use cover-crop but avatar-bleed is unaddressed ", .source "*(RU-30/RU-31 \"5–6\" threshold-adjacent)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " no icon renders ", .val .craftIconUpscaleMax 0 [.sep "≥", .num 0, .sep "×"], .text " its source-design size; the smallest embedded text in any scaled screenshot stays legible; images correctly use `background-size:cover`/`object-fit:cover` in fixed containers ", .source "*(Refactoring UI p.208–215; RU-30/31 \"5–6\")*", .text "."],
      .rung false 6 "6" [.text " — + the smallest scaled-screenshot text renders ", .val .craftScreenshotTextMin 0 [.sep "≥", .num 0, .sep "px"], .text " and no small icon shows merged detail at true render size ", .source "*(Refactoring UI p.210,212–213; RU-30 \"Measure\")*", .text "; every logo is the real file in its own colors and no picture slot is empty ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + the correct technique is applied for every size mismatch — a small icon in a larger container (showcase page only `[derived]`), or a purpose-drawn/simplified variant — never naive scaling ", .source "*(Refactoring UI p.208–209; RU-30 \"7–8\")*", .text "."],
      .rung false 8 "8" [.text " — + a subtle inset box-shadow/inner border is applied on avatars/photos prone to background-bleed, never a hard colored border ", .source "*(Refactoring UI p.216–217; RU-31 \"7–8\")*", .text "."],
      .rung false 9 "9" [.text " — + both techniques hold together consistently across every instance: a fixed-aspect cropped grid AND inset-shadow-contained avatars ", .source "*(Refactoring UI p.214–217; RU-31 \"7–8\"/\"9–10\")*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the ✓ examples: icon-in-a-larger-circle (showcase page only `[derived]`) or a purpose-redrawn ", .num .example "48px", .text " icon, a device-captured/cropped screenshot, a purpose-simplified favicon, a uniform cover-cropped grid, and clean `", .num .example "inset 0 0 0 1px hsla(0,0%,0%,.1)", .text "` avatar edges ", .source "*(Refactoring UI p.208–217; RU-30/31 \"9–10\")*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no icons, logos, screenshots, or user imagery)."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — RU-30 medium and RU-31 medium (both constituent sources); unanimous."] } ]
  gap := [""]
}

def CRAFT_10 : Rule := {
  id := .CRAFT_10
  title := "The self-audit question"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Standing calibration: in front of strong work, ask which move here would I not have thought of — and fold the move into the system."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Refactoring UI closes on exactly this practice as the engine of continuous improvement (p.249), paired with its parting warning, p.246. Mechanism: taste grows by decomposing admired work into named, reusable moves — inspiration that stays un-decomposed never changes what you build."] },
    { kind := .test, label := "Objective test.",
      head := [.text " Process check: the team's review notes on admired references contain extracted, NAMED moves (not \"looks nice\"); each adopted move lands as a rule in the design system, not a one-off; a growing inspiration folder with zero extracted rules = the practice is not running."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Screenshot folders of \"inspiration\" never decomposed into usable rules."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " They separate panels with background shifts, zero borders — adopt: border-last policy filed into the system."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — inspiration is collected (screenshot folders) with zero extracted moves, nothing sourced into the design system ", .source "*(source: Refactoring UI p.249 — the closing self-audit practice; [derived] — no per-book scoring entry exists for this practice; low-tier process-only convention shared with RU-36/LU-#30-class principles)*", .text "."],
      .rung false 2 "2" [.text " — some references are decomposed into named moves, others are left \"looks nice\"-only; extracted moves live only in notes, absent from the system ", .source "*([derived], same convention)*", .text "."],
      .rung false 4 "4" [.text " — most references are decomposed but landing in the system is inconsistent; conflicting moves are discarded solely for violating existing rules, without adjudication ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every logged reference carries ", .val .craftExtractedMovesMin 0 [.sep "≥", .num 0], .text " extracted move named as a reusable rule, not just \"looks nice\" ", .source "*(Refactoring UI p.249; [derived] threshold)*", .text "."],
      .rung false 6 "6" [.text " — + each adopted move is traceable to a written rule actually living in the design system, not just in notes ", .source "*(Refactoring UI p.249; [derived])*", .text "."],
      .rung false 7 "7" [.text " — + at least one extracted move is dated within the current work cycle/project period — the practice is actively running, not historical only ", .source "*([derived] cadence check)*", .text "."],
      .rung false 8 "8" [.text " — + at least one recorded case exists where an admired move led to REVISING or extending an existing system rule, per the book's own \"don't let existing beliefs hold back your designs\" caveat ", .source "*(Refactoring UI p.246,249)*", .text "."],
      .rung false 9 "9" [.text " — + the practice runs on a standing cadence — recurring dated extractions across multiple work cycles, not a one-time burst ", .source "*([derived] extension of the cadence check)*", .text "."],
      .rung false 10 "10" [.text " — ✓ matches the book's closing standard fully: every admired reference decomposed into named moves, every adopted move landing in the system, and the system itself demonstrably revised over time by what was learned ", .source "*(Refactoring UI p.246,249; [derived] — synthesized since no per-book scoring entry exists for this closing practice)*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no review-notes/design-system process artifact available to audit)."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " low (1) — no per-book scoring entry exists for the closing p.249 practice; derived low by the experts' shared convention that process-only, artifact-dependent principles sit in the low tier (RU-36, LU-#30 class)."] } ]
  gap := [""]
}

def CRAFT_11 : Rule := {
  id := .CRAFT_11
  title := "The marks of a default look are removed when nobody chose them [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A generated design carries marks that appear where no decision was made: a default look, a default hue, a default layout, a default phrase. One mark is a slip; a cluster reads as nobody's work and spends the trust ", .ref .CRAFT_1, .text " buys. Every mark on the checklist `machine-made-marks.md` (in this folder) is either removed or named in the design lock as part of the picked look (on an app screen the lock opens no mark that another rule fails there with no exception `[derived]`); an element that shows a real figure or a real person is no mark."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; owner feedback named it, and three sources entail it:"],
      lines := [
      .bullet [.text "Laws of UX, quoted under ", .ref .CRAFT_1, .text ", p.84. Mechanism: a look the viewer has met on a hundred generated pages is recognized inside that first glance, and the verdict that nobody designed this becomes the prior before any content is read."],
      .bullet [.text "Refactoring UI, quoted under ", .ref .CRAFT_5, .text ", p.222. Mechanism: a default left in place reads as an un-made decision; the marks are the defaults of a generator where the book names the defaults of a browser."],
      .bullet [.text "Universal Principles, quoted under ", .ref .CRAFT_7, .text ", p.256. Mechanism: the viewer tells care from neglect by a discernible decision behind each element; a mark is an element with no decision behind it."],
      .bullet [.text "Convergence: the same element is a mark when a default supplied it and a choice when the lock names it, so the test reads the lock, not the element alone."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Walk the checklist `machine-made-marks.md` (in this folder) on the screen. (", .num .marker "1", .text ") Count the marks present that the design lock does not name. (", .num .marker "2", .text ") The four default looks, each a fail when no lock names it: a cream ground with a serif display face; a near-black ground with one neon accent; newspaper hairlines with labels in capitals; flat color with hard offset shadows. (", .num .marker "3", .text ") A rounded-square icon tile above every heading or card title = one mark, counted once per screen. (", .num .marker "4", .text ") NOT marks: a tile that shows a real figure with its small chart, a status chip with an icon, a ring that shows a real score, a disc with a person's initials — each shows a real fact (", .ref .CRAFT_6, .text "). (", .num .marker "5", .text ") On an app screen `[derived]` the lock opens no mark that another rule fails there with no exception: an icon on a ground of its own (", .ref .CRAFT_13, .text "), the gradient fills and the coloured side border that ", .ref .CRAFT_5, .text " fails, a glow (", .ref .DEPTH_4, .text "); such a mark counts as unchosen whatever the lock says."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A dashboard on a cream ground with a serif headline, an icon tile above each card title, a gradient button and three tiles of one big figure each — four marks, and no lock line for any of them."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The same screen after the pass: a white ground, the product's own typeface, headings with no tile, a flat button; the three tiles stay, each showing a real figure with its history."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — one of the four default looks whole, with no lock line that names it, OR ", .num .rung "≥5", .text " unchosen marks in one view ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "3–4", .text " unchosen marks in one view, or one mark repeated on every card or heading ", .source "*([derived])*", .text "."],
      .rung false 4 "4" [.text " — ", .num .rung "1–2", .text " unchosen marks remain ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " zero unchosen marks of the checklist in the view; any mark present is named in the design lock as part of the picked look ", .source "*([derived])*", .text "."],
      .rung false 6 "6" [.text " — + the same holds on every screen of the surface, its empty, loading and error states included ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + the copy carries none of the phrasing marks of the checklist ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + every picture-like element shows a real fact (a real figure, a real state, a real person); none is decoration in the shape of data ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + a second reviewer who walks the checklist alone also finds zero unchosen marks ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — ✓ the look is traceable to its sources: the type, the palette, the ground, the radius and the density each have a line in the design lock or the brand, and no element exists only because a default supplied it ", .source "*([derived])*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — derived principle with no direct expert weight line; seeded by ", .ref .CRAFT_1, .text " (medium) and ", .ref .CRAFT_7, .text " (low)."] } ]
  gap := [""]
}

def CRAFT_12 : Rule := {
  id := .CRAFT_12
  title := "A new design at the level of its references, never a copy [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The best product of the category sets the bar, and a design reaches it as a NEW design: each component takes its reference one by one, never one product's page in other colors. A reference chosen for a strong trait keeps that trait at full strength or leaves the set; traits are never blended into a safe average. The screen shows the product's own subject with real content: with the name hidden it reads as a product of its category and as nobody else's."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; owner feedback named it, and three sources entail it:"],
      lines := [
      .bullet [.text "Refactoring UI, quoted under ", .ref .CRAFT_10, .text ", p.246. Mechanism: ", .ref .CRAFT_10, .text " folds a named move of admired work into the system; a move is a decision one can name and re-use, a copied page is a result one can only repeat."],
      .bullet [.text "Refactoring UI, quoted under ", .ref .CRAFT_3, .text ": \"Every design has some sort of personality\" (p.20). Mechanism: a copied page carries the personality of the product it was copied from; with another logo on it the screen says nothing about this one."],
      .bullet [.text "Universal Principles, quoted under ", .ref .CRAFT_6, .text ", p.190. Mechanism: a generic dashboard, chat or figure card in the place of the product's own subject says nothing that this product alone could say."],
      .bullet [.text "Convergence: a copy and an average fail the same way from two sides: the copy has another product's decisions, the average has none."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") The copy test: lay the screen beside each reference; the page layout, the section order and the component set of ONE reference, reproduced in other colors = fail. (", .num .marker "2", .text ") Each main component names its own reference (they may differ per component) and the one trait taken from it. (", .num .marker "3", .text ") The logo-swap test: with another company's name and logo on it, would the first screen still be plausible? Yes = fail. (", .num .marker "4", .text ") The covered test: with the name hidden, a reader names the category, could do the main task, and can point at what is this product's own. (", .num .marker "5", .text ") The screen shows the product's own subject with real content; a generic dashboard, chat or figure card in its place = fail. (", .num .marker "6", .text ") A reference trait that was softened (its color muted, its radius rounded off, its typeface swapped for a safer one) is restored, or the reference is dropped."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A leading tracker's issue list, column for column, in the client's blue; or five references blended until the screen has no edge left: grey, rounded, system font."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The list takes its row density from one reference, its filter bar from another and its state marks from a third, each trait at full strength, around one move that belongs to this product's subject."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — the page layout, the section order and the component set of one reference reproduced in other colors, OR a generic dashboard in the place of the product's own subject ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — the page is new, but ", .num .rung "≥2", .text " components are lifted whole from one product with no trait named, or the first screen passes the logo-swap test as plausible ", .source "*([derived])*", .text "."],
      .rung false 4 "4" [.text " — the components name their references, but ", .num .rung "≥1", .text " strong trait was softened into a safe average (a muted color, a safer typeface, a softer radius) ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " no reference is reproduced as a page; each main component names its reference and its one trait; the screen shows the product's own subject with real content ", .source "*([derived])*", .text "."],
      .rung false 6 "6" [.text " — + every kept trait stands at the strength of its reference; a reference that could not stay strong was dropped ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + the logo-swap test fails: with another name the screen is no longer plausible ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + the covered test passes with a reader who has not seen the work: the category, the main task and what is this product's own ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + the screen stands beside the best product of its category at an aligned grid, one spacing rhythm, a real type scale and a clear hierarchy, with no check of this library failing ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — ✓ as clean as the best of its category and more its own: a reader names the one move that no reference has ", .source "*([derived])*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no reference set and no category to compare with)."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — derived principle with no direct expert weight line; seeded by ", .ref .CRAFT_3, .text " (medium), ", .ref .CRAFT_6, .text " (medium) and ", .ref .CRAFT_10, .text " (low)."] } ]
  gap := [""]
}

def CRAFT_13 : Rule := {
  id := .CRAFT_13
  title := "One icon set, one stroke [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " A product uses ONE icon library at one stroke weight (", .val .craftIconStrokeRegular 0 [.num 0, .sep ".", .num 1, .sep "px"], .text " beside regular text, ", .val .craftIconStrokeMedium 0 [.num 0, .sep "px"], .text " beside medium text), one size step per level, outline for dense tools; a filled icon appears only as the active state of the same outline icon. Never an emoji or a text glyph as an icon; never a marketing icon style (duotone, gradient, illustrative) inside the product; never navigation by icon alone (", .ref .DENS_8, .text "). An icon takes its colour from the text beside it, never a colour of its own: the same ink, or one grey tier lighter where its weight would outweigh the label (", .ref .HIER_6, .text "); its states come from that colour, and beside the word of a state in its state colour the icon takes that colour `[derived]`. On an app screen it has no ground of its own `[derived]`; a ground appears only where a set of marks needs one (the logos of connected tools), and then the whole set takes one neutral treatment."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; owner feedback named it, and two sources entail it:"],
      lines := [
      .bullet [.text "Refactoring UI, quoted under ", .ref .CRAFT_9, .text ", pp.208–209. Mechanism: an icon is drawn for one size and one stroke; two sets on one screen show two detail budgets side by side."],
      .bullet [.text "Refactoring UI, quoted under ", .ref .CRAFT_3, .text ", p.25. Mechanism: the same holds for stroke and fill; a mixed convention reads as an unresolved decision."],
      .bullet [.text "Convergence: an emoji is an icon of another set, with its own colors, its own stroke and a rendering that changes per platform; it breaks all three conventions at once. A text glyph that stands as an icon is drawn by the text face, not by the set: it breaks one."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") List every icon on the surface with its library, its stroke width and its fill: one library and one stroke (", .val .craftIconStrokeRegular 0 [.num 0, .sep ".", .num 1, .sep "px"], .text " beside regular text, ", .val .craftIconStrokeMedium 0 [.num 0, .sep "px"], .text " beside medium), or fail. (", .num .marker "2", .text ") Filled and outline icons at one level = fail, except the filled twin as the active state of the same icon. (", .num .marker "3", .text ") An emoji standing as an icon = fail (rung ", .num .marker "0", .text "). A text glyph (an arrow, a star or a check character) standing as an icon = fail, counted as a second set (rung ", .num .marker "2", .text "): it stands as an icon when it is alone in a control, when it marks a list item, a state or a navigation item, or when it ends a button or link label where the set's icon would sit; an arrow between two values in running text or in a table cell is text. (", .num .marker "4", .text ") Duotone, gradient or illustrative icons inside the product = fail; they belong to showcase pages. (", .num .marker "5", .text ") One size step per level of the hierarchy (scaling: ", .ref .CRAFT_9, .text "). (", .num .marker "6", .text ") `[derived]` On an app screen, an icon on a ground of its own (a square, a disc or a tile behind it) = fail, outside a set of marks that takes one neutral treatment (the logos of connected tools)."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A sidebar of thin outline icons with two filled ones from another set, and a rocket emoji before \"Launch\" on the primary button."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One outline set at 1.5px everywhere; the active nav item shows the filled twin of its own icon; the button reads \"Launch\" with the set's own icon or none."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score (0–10).",
      lines := [
      .rung false 0 "0" [.text " — an emoji stands as an icon, OR ", .num .rung "≥3", .text " icon styles share one screen (outline, filled, duotone) ", .source "*([derived])*", .text "."],
      .rung false 2 "2" [.text " — two libraries, or two stroke weights at one text size, or a text glyph standing as an icon, on one screen ", .source "*([derived])*", .text "."],
      .rung false 4 "4" [.text " — one library, but filled and outline icons are mixed at one level outside the active state ", .source "*([derived])*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " one library and one stroke weight per text size across the surface; no emoji and no text glyph as an icon ", .source "*([derived])*", .text "."],
      .rung false 6 "6" [.text " — + a filled icon appears only as the active twin of the same outline icon ", .source "*([derived])*", .text "."],
      .rung false 7 "7" [.text " — + one size step per level of the hierarchy, each icon at the size it was drawn for (", .ref .CRAFT_9, .text ") ", .source "*([derived])*", .text "."],
      .rung false 8 "8" [.text " — + no marketing icon style inside the product (duotone, gradient, illustrative) ", .source "*([derived])*", .text "."],
      .rung false 9 "9" [.text " — + every icon that carries an action or a destination also carries its label (", .ref .DENS_8, .text ") ", .source "*([derived])*", .text "."],
      .rung false 10 "10" [.text " — ✓ one set, one stroke and one size scale across every screen and state of the product, a custom-drawn icon included: it is drawn on the set's own grid and stroke ", .source "*([derived])*", .text "."],
      .plain [.text "Score = highest rung whose condition + all below hold. N/A if no instances on the surface (no icons). On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight:",
      head := [.text " medium (2) — derived principle with no direct expert weight line; seeded by ", .ref .CRAFT_1, .text " (medium) and ", .ref .CRAFT_9, .text " (medium)."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "aesthetic-usability-and-craft.md"
  blocks := [prose1, .rule CRAFT_1, .rule CRAFT_2, .rule CRAFT_3, .rule CRAFT_4, .rule CRAFT_5, .rule CRAFT_6, .rule CRAFT_7, .rule CRAFT_8, .rule CRAFT_9, .rule CRAFT_10, .rule CRAFT_11, .rule CRAFT_12, .rule CRAFT_13] }

end DesignRules.Lib.AestheticUsabilityAndCraft
