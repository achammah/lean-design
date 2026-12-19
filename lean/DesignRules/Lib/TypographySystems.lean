import DesignRules.Basic

/-! The rule file `typography-systems.md` as source. -/

namespace DesignRules.Lib.TypographySystems
open DesignRules

def prose1 : Block := .prose [
  [.text "# Typography Systems"],
  [],
  [.text "Pillars: 1, 4."],
  [],
  [.text "---"],
  []
]

def TYPE_1 : Rule := {
  id := .TYPE_1
  title := "Constrained type system: few faces, a real scale"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " ", .val .typoTypefaces 0 [.num 0, .sep "–", .num 1], .text " typefaces at a small set of hand-tuned, whole-pixel sizes with meaningful steps; never a per-instance size zoo. On an app screen `[derived]`: one family, weights ", .val .typoFontWeightsApp 1 [.num 0, .sep " to ", .num 1], .text ", body text ", .val .typoBodyMinSize 0 [.num 0, .sep "px"], .text " or more, labels and meta ", .val .typoTextFloor 0 [.num 0, .sep "px"], .text " or more, nothing under ", .val .typoTextFloor 0 [.num 0, .sep "px"], .text ", and every other size set as a RATIO to the body text: card and section titles ", .val .typoTitleRatio 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", the page title ", .val .typoPageTitleRatio 0 [.sep "about ", .num 0], .text ", the figure of a tile ", .val .typoTileFigureRatio 0 [.sep "about ", .num 0], .text ", and at most ONE figure per screen at ", .val .typoHeroFigureRatio 0 [.num 0, .sep " to ", .num 1], .text " times the body, for the one fact that the screen is read against; ", .val .typoSizeCountApp 0 [.num 0, .sep " to ", .num 1], .text " sizes. `[derived]` The weight range, the type size band (", .ref .TYPE_5, .text "), the label case and the showcase type scale are style settings of the design record. The default of each is the value stated here; another value applies only when the record picks it."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "About Face (Ch17, p.423). Mechanism: visual efficiency means the eye finds what matters fast; many typefaces fragment attention across low-value elements."],
      .bullet [.text "About Face (Ch17, p.423). Mechanism: near-identical-but-not-identical values read as unintentional sloppiness — the mismatch itself signals \"not designed.\""],
      .bullet [.text "Refactoring UI (p.71–72). Mechanism: at the small end a couple of pixels is a 33% jump; at the large end 20px is only 4% — linear scales waste decision time and breed inconsistency."],
      .bullet [.text "Refactoring UI (p.104): a modular (ratio-based) type scale ends up with many sizes that fall between pixels and \"you usually need more sizes\" than a clean ratio provides. Mechanism: hand-crafted rounded scales beat mathematically \"pure\" ones for interface work."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count active typefaces per screen: ", .val .typoTypefaces 1 [.sep "≤", .num 0], .text ". Count distinct type sizes: ", .val .typoSizeCountMax 0 [.sep "≤~", .num 0, .sep "–", .num 1], .text " on a dense screen. Every size a whole (non-fractional) pixel on the defined scale — any `.xxx`px value is an unrounded modular-scale artifact. For the sizes in use on one surface, compute `(value[", .num .marker "n+1", .text "] − value[n]) / value[n]` for every adjacent pair: each step ", .val .typoStepMin 0 [.sep "≥ ~", .num 0, .sep "%"], .text " (the defined scale may hold closer steps at its small end, as the ✓ example does `[derived]`). Two sizes nearly-but-not-exactly equal = ", .ref .SPACE_3, .text " violation (make them identical or meaningfully different). App screens `[derived]`: count rendered sizes: ", .val .typoSizeCountApp 0 [.num 0, .sep " to ", .num 1], .text ", read at the design window and as ratios to the body text: labels and meta ", .val .typoLabelRatio 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2], .text " (never under ", .val .typoTextFloor 0 [.num 0, .sep "px"], .text "), card and section titles ", .val .typoTitleRatio 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", the page title ", .val .typoPageTitleRatio 0 [.sep "about ", .num 0], .text ", the figure of a tile ", .val .typoTileFigureRatio 0 [.sep "about ", .num 0], .text ", and at most ONE figure per screen at ", .val .typoHeroFigureRatio 0 [.num 0, .sep " to ", .num 1], .text " (a second one = flag); a screen whose every text sits under ", .val .typoTopTextRatioMin 0 [.num 0, .sep ".", .num 1], .text " times its body has no first thing to read (", .ref .HIER_1, .text "); inside one layout the sizes follow the window by ONE factor for the whole page, so that every ratio stays, and no heading has a fluid size of its own (a layout for a phone sets its own ratios: ", .ref .LAY_6, .text "); they are whole pixels at the design window, and are read there; the body with its labels and meta is the one defined close pair; the other steps are ", .val .typoStepMinApp 0 [.sep "≥ ~", .num 0, .sep "%"], .text " (the ", .val .typoStepMin 0 [.num 0, .sep "%"], .text " test applies to the sizes in use on a showcase page, whose headline is display text; the one large figure of an app screen does not make it such a page); weights in use are ", .val .typoFontWeightsApp 0 [.num 0, .sep ", ", .num 1, .sep " and ", .num 2], .text " only (never ", .val .typoFontWeightsNever 0 [.num 0, .sep " or ", .num 1], .text ", the Chinese, Japanese and Korean headings and the headings of the \"Heavy\" range below apart, no light weight under ", .val .typoLightWeightMinSize 0 [.num 0, .sep "px"], .text "); \"bold\" as a weight to write, in a rule or an example of this library, reads on an app screen as the heaviest of these weights (the contrast floor of ", .ref .COLOR_6, .text " keeps its own measure of bold text); inside one role emphasis is one weight step, never another size; labels in sentence case; small spaced capitals only for the group labels of a side bar and for column heads, with a letter spacing of ", .val .typoCapsSpacing 0 [.num 0, .sep ".0", .num 1, .sep "em to ", .num 2, .sep ".", .num 3, .sep "em"], .text "; tracking follows size and face: body text takes none, and no text under ", .val .typoNegTrackingMinSize 0 [.num 0, .sep "px"], .text " takes a negative one; a heading of ", .val .typoTightHeadingMin 0 [.num 0, .sep "px"], .text " or more may tighten, often by ", .val .typoHeadingSpacing 0 [.sep "-", .num 0, .sep ".0", .num 1, .sep "em to -", .num 2, .sep ".0", .num 3, .sep "em"], .text ", as far as its face needs and never past ", .val .typoTrackingFloor 0 [.sep "-", .num 0, .sep ".0", .num 1, .sep "em"], .text "; a mono or wide face may stay at zero at every size; Arabic text takes no letter spacing; never a small label in capitals above a heading (", .ref .HIER_12, .text "). The rungs below read \"step\" and \"near-duplicate\" with this reading. Weight range `[derived]`: the default \"Standard\" range is the three weights above, each with a role. The \"Light\" range keeps ", .val .typoWeightsLight 0 [.num 0, .sep " and ", .num 1], .text ", with ", .val .typoWeightsLight 1 [.num 0], .text " on ", .val .typoLightAccentRolesMax 0 [.num 0], .text " role per screen at most. The \"Heavy\" range, for a bold look, keeps ", .val .typoWeightsHeavy 0 [.num 0, .sep " and ", .num 1], .text " for text and sets headings at ", .val .typoWeightsHeavy 1 [.num 0], .text "; it applies only when the design record picks it. On a Chinese, Japanese or Korean screen, headings may take ", .val .typoCjkHeadingWeight 0 [.num 0], .text ", with ", .val .typoCjkWeightCountMax 0 [.num 0], .text " weights at most in all. Label case `[derived]`: the default \"Sentence case\" is the reading above. \"Figure label\" also sets the label of the one main figure in small spaced capitals, with its count. \"None\" sets no capitals anywhere. Each keeps one capitals style per product and no small label above a heading. Showcase type scale `[derived]`: the default \"Standard\" scale sets display text at ", .val .typoDisplaySize 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text ". The hero headline sits at ", .val .typoHeroHeadline 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " on desktop and ", .val .typoHeroHeadlinePhone 0 [.num 0, .sep " to ", .num 1, .sep "px"], .text " on a phone, at a line height of ", .val .typoHeroLeading 0 [.num 0, .sep ".0", .num 1, .sep " to ", .num 2, .sep ".0", .num 3], .text ". Heading levels stand at least ", .val .typoHeadingLevelRatio 0 [.num 0, .sep ".", .num 1], .text " times apart from ", .val .typoWideLayoutFrom 0 [.num 0, .sep "px"], .text " up, and ", .val .typoHeadingLevelRatio 1 [.num 0, .sep ".", .num 1], .text " below. The \"Large\" scale sets display text above ", .val .typoDisplaySize 2 [.num 0, .sep "px"], .text ", and the record names its phone size."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A furniture-listing card using 10 different font sizes; a dashboard mixing a serif headline font, a rounded sans for buttons, monospace numbers, and a script \"tip of the day\" widget; a 4:5-ratio modular scale from 16px yielding 12.8, 20, 25, 31.25, 39.06px — fractional and inconsistently spaced. A working screen that opens on a 40px headline sentence; labels at 10px in heavy capitals. Body text at -0.01em; a 64px headline at -0.06em; a Korean heading at 500 that barely parts from 400 body text."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " One family, 3 weights, a hand-crafted 12/14/16/18/20/24/30/36/48/60/72px scale — every value a round pixel, the steps widening as the sizes grow. An app screen takes few of these steps, each as a ratio to its body text: 14px body, 12px labels, a page title and tile figures at about 2 times the body (28 or 30px), at most ONE figure at 4 to 6 times (56px or more), weights 400, 500 and 600 `[derived]`. Body at 0; a 64px headline at -0.03em, or at 0 in a mono face; the Korean heading at 700."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-03 (p.99–107 — the too-many-font-sizes furniture card ✗ vs the 10-step hand-crafted 12–72px scale ✓)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " ", .num .rung "≥4", .text " active typefaces on the screen, OR ", .num .rung "≥9", .text " distinct rendered type sizes, OR ", .num .rung "≥2", .text " fractional (`.xxx`px) sizes from an unrounded modular scale ", .source "*(source: About Face Ch17 p.423 \"one or two typefaces… a few sizes\"; Refactoring UI p.104 fractional-scale artifact)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "3", .text " typefaces, or ", .num .rung "7–8", .text " distinct sizes, or ", .num .rung "≥2", .text " adjacent scale steps under ", .val .typoStepMin 0 [.sep "~", .num 0, .sep "%"], .text " ", .source "*(source: About Face p.423; Refactoring UI p.71–72 \"no two values… closer than about 25%\")*", .text "."],
      .rung false 4 "4" [.text " — ", .val .typoTypefaces 1 [.sep "≤", .num 0], .text " typefaces and ", .val .typoSizeCountMax 1 [.sep "≤", .num 0], .text " sizes, but exactly one residual defect: one fractional value, one sub-", .val .typoStepMin 0 [.num 0, .sep "%"], .text " step, or one nearly-equal-but-not-identical size pair (", .val .typoNearDupGap 0 [.sep "<", .num 0, .sep "%"], .text " apart) ", .source "*(source: Refactoring UI p.71–72, p.104; About Face p.423 \"adjust them to be the same size\")*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .typoTypefaces 1 [.sep "≤", .num 0], .text " typefaces, ", .val .typoSizeCountMax 1 [.sep "≤", .num 0], .text " distinct rendered sizes, every size a whole pixel, every adjacent step ", .val .typoStepMin 0 [.sep "≥ ~", .num 0, .sep "%"], .text ", zero near-duplicate (", .val .typoNearDupGap 0 [.sep "<", .num 0, .sep "%"], .text " apart, non-identical) pairs ", .source "*(source: About Face p.423; Refactoring UI p.71–72, p.104)*", .text ". On an app screen: ", .val .typoSizeCountApp 0 [.num 0, .sep " to ", .num 1], .text " rendered sizes at the design window, each a ratio to the body text (labels ", .val .typoLabelRatio 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2], .text " and never under ", .val .typoTextFloor 0 [.num 0, .sep "px"], .text ", card titles ", .val .typoTitleRatio 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", page title and tile figures ", .val .typoPageTitleRatio 0 [.sep "about ", .num 0], .text ", at most ONE figure per screen at ", .val .typoHeroFigureRatio 0 [.num 0, .sep " to ", .num 1], .text "), the body with its labels as the one defined close pair, the other steps ", .val .typoStepMinApp 0 [.sep "≥ ~", .num 0, .sep "%"], .text " `[derived: the app-screen reading]`."],
      .rung false 6 "6" [.text " — + every rendered size drawn from ONE defined scale, not ad-hoc values that happen to comply ", .source "*(source: Refactoring UI p.71–72 — a \"system… truly useful\")*", .text "."],
      .rung false 7 "7" [.text " — + the scale is hand-crafted and rounded: tight steps at the small end, widening toward the large end, zero fractional values anywhere in the defined scale ", .source "*(source: Refactoring UI p.104)*", .text "."],
      .rung false 8 "8" [.text " — + weight/size differences each traceable to a reason — no two treatments differing without a role distinction (verify: pick any two differing text styles, name the role each encodes) ", .source "*(source: About Face p.423 \"every difference… should be there for a reason\")*", .text "."],
      .rung false 9 "9" [.text " — + the defined scale is sufficiently dense for real use (", .val .typoScaleStepsBest 0 [.sep "~", .num 0, .sep "–", .num 1], .text " type steps) and visibly reused across the whole surface with no off-scale one-offs *[derived: Refactoring UI p.", .num .source "104", .text " ✓ ", .num .example "12–72px", .text " scale + p.", .num .source "71–72", .text "]*."],
      .rung false 10 "10 — ✓:" [.text " one family, ", .val .typoFontWeightCountBest 0 [.sep "~", .num 0], .text " weights, a ", .num .example "12–72px", .text "-class hand-crafted whole-pixel scale, the steps widening as the sizes grow, zero unjustified variation anywhere on the surface ", .source "*(source: Refactoring UI p.104 ✓ example; About Face p.423)*", .text ". On an app screen the same holds for its ", .val .typoSizeCountApp 0 [.num 0, .sep " to ", .num 1], .text " sizes: the one defined close pair, the other steps ", .val .typoStepMinApp 0 [.sep "≥ ~", .num 0, .sep "%"], .text ", with at most ONE figure at ", .val .typoHeroFigureRatio 0 [.num 0, .sep " to ", .num 1], .text " times the body, at weights ", .val .typoFontWeightsApp 1 [.num 0, .sep " to ", .num 1], .text " `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface. On an app screen, a screen that breaks a `[derived]` check of the objective test that has a count, a measure or a clear yes or no scores under ", .num .marker "5", .text " `[derived]`. A value of a style setting that the design record picks (weight range, type size band, label case, showcase type scale) replaces the default it names in every rung `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — both experts high (Refactoring UI: a foundational system decision for consistency; About Face: \"directly gates scannability; a top-line craft signal\")."] } ]
  gap := [""]
}

def TYPE_2 : Rule := {
  id := .TYPE_2
  title := "Line-height: proportional to measure, inverse to size"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Longer lines need MORE leading (the eye must re-find the next line); larger text needs LESS (headlines near ", .val .typoHeadlineLeading 0 [.num 0, .sep ".", .num 1], .text ", body ", .val .typoBodyLeading 0 [.sep "~", .num 0, .sep ".", .num 1], .text "); no universal value. Body text of two lines or more never sits under ", .val .typoBodyLeadingFloor 0 [.num 0, .sep ".", .num 1], .text ", and scripts with tall marks take more."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI (p.125). Mechanism: a 1.5 line-height great for body copy is absurd for a large headline, which needs closer to 1."],
      .bullet [.text "Refactoring UI (p.123). Mechanism: leading exists to let the eye reliably relocate the next line after the horizontal return sweep."],
      .bullet [.text "Universal Principles (p.148): leading (baseline-to-baseline) = type size + 1 to 4pt for standard text. Mechanism: a documented optimal band, not taste."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Measure ", .val .typoWideMeasure 0 [.sep "> ~", .num 0, .sep "ch"], .text " → line-height ", .val .typoWideLeadingMin 0 [.sep "≥ ", .num 0, .sep ".", .num 1, .sep "–", .num 2], .text ", not the default ", .val .typoBodyLeading 0 [.num 0, .sep ".", .num 1], .text ". (", .num .marker "2", .text ") Headline ", .val .typoHeadlineMinSize 0 [.sep "≥ ", .num 0, .sep "px"], .text " → line-height ", .val .typoHeadlineLeadingBand 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3], .text "; body-value leading (", .val .typoBodyLeading 0 [.num 0, .sep ".", .num 1], .text ") on a ", .num .example "40px", .text " headline = fail. (", .num .marker "3", .text ") Standard body text set for print: leading within size + ", .val .typoLeadingOverSize 0 [.num 0, .sep "–", .num 1, .sep "pt"], .text ". On a screen the reader follows the body band of check (", .num .marker "4", .text "), which wins where the two differ `[derived]`. Visual check: gaps between headline lines look tighter than gaps between body-paragraph lines, never looser. (", .num .marker "4", .text ") `[derived]` Body text of two lines or more under ", .val .typoBodyLeadingFloor 0 [.num 0, .sep ".", .num 1], .text " = fail. Body at a normal measure sits at ", .val .typoBodyLeadingBand 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text "; display text keeps check (", .num .marker "2", .text "). (", .num .marker "5", .text ") Scripts with tall marks: Arabic body ", .val .typoArabicLeading 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", headings ", .val .typoArabicLeading 1 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ". Hebrew headings ", .val .typoHebrewLeading 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", body ", .val .typoHebrewLeading 1 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ", and ", .val .typoHebrewLeading 2 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text " with vowel points. Chinese, Japanese and Korean body ", .val .typoCjkBodyLeading 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep ".", .num 3], .text ". (", .num .marker "6", .text ") A box that clips keeps room for diacritics and italic descenders: render a Vietnamese name and an italic \"gyp\"; no mark is cut."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A long-form paragraph set ~120 characters wide at line-height 1.25 — readers lose their place, re-reading or skipping lines. A two-line headline at line-height 1.5 (the same value as its body text) with gaping vertical space between its lines. An Arabic paragraph at 1.4 with its dots clipped."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The wide paragraph raised to 1.75, giving the eye enough vertical separation to track lines. The headline dropped to 1.0, reading as one cohesive block over a separately tuned, airier body paragraph. The Arabic paragraph at 1.7, no mark cut."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-21 (p.123 — 1.25 ✗ vs 1.75 ✓ at the same wide measure; p.125 — headline at 1.5 ✗ vs 1 ✓)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " any wide block (", .val .typoWideMeasure 0 [.sep ">~", .num 0, .sep "ch"], .text ") at line-height ", .num .rung "≤ 1.3", .text ", OR any headline ", .val .typoHeadlineMinSize 0 [.sep "≥ ", .num 0, .sep "px"], .text " at body-value leading (", .val .typoBodyLeading 0 [.sep "~", .num 0, .sep ".", .num 1], .text ") ", .source "*(source: Refactoring UI p.123 \"1.25\" wide-measure fail; p.125 headline-at-1.5 fail)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "≥2", .text " wide-measure blocks below ", .val .typoWideLeadingMin 1 [.num 0, .sep ".", .num 1], .text ", or ", .num .rung "≥2", .text " headlines at body-value leading ", .source "*(source: Refactoring UI p.123, p.125)*", .text "."],
      .rung false 4 "4" [.text " — exactly one residual defect: one wide block below ", .val .typoWideLeadingMin 1 [.num 0, .sep ".", .num 1], .text " while others comply, OR one headline at body-value leading, OR body leading more than ", .num .rung "1pt", .text " outside the size+", .val .typoLeadingOverSize 0 [.num 0, .sep "–", .num 1, .sep "pt"], .text " band ", .source "*(source: Refactoring UI p.123, p.125; Universal Principles p.148)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every body block ", .val .typoWideMeasure 0 [.sep "> ~", .num 0, .sep "ch"], .text " has line-height ", .val .typoWideLeadingMin 1 [.sep "≥ ", .num 0, .sep ".", .num 1], .text ", every headline ", .val .typoHeadlineMinSize 0 [.sep "≥ ", .num 0, .sep "px"], .text " has line-height ", .val .typoHeadlineLeadingMax 0 [.sep "≤ ~", .num 0, .sep ".", .num 1], .text ", and standard body leading sits within size + ", .val .typoLeadingOverSize 0 [.num 0, .sep "–", .num 1, .sep "pt"], .text " ", .source "*(source: Refactoring UI p.123, p.125; Universal Principles p.148)*", .text ". `[derived]` No body text of two lines or more sits under ", .val .typoBodyLeadingFloor 0 [.num 0, .sep ".", .num 1], .text ", every script with tall marks holds its band, and no mark is clipped."],
      .rung false 6 "6" [.text " — + wherever a multi-line headline sits near body copy, its inter-line gaps read visibly tighter than the body's ", .source "*(source: Refactoring UI p.125 mechanism)*", .text "."],
      .rung false 7 "7" [.text " — + body leading holds precisely within the size+", .val .typoLeadingOverSize 0 [.num 0, .sep "–", .num 1, .sep "pt"], .text " band across ALL body text on the surface, not only a spot-checked sample *[derived: Universal Principles p.", .num .source "148", .text "]*."],
      .rung false 8 "8" [.text " — + every leading value is chosen proportionally to its own measure/size pairing (no reused value copy-pasted across a differently-measured block) ", .source "*(source: Refactoring UI p.123 \"leading and paragraph width should be proportional\")*", .text "."],
      .rung false 9 "9" [.text " — + the same measure-to-leading mapping is reused consistently site-wide — no one-off leading values *[derived: Refactoring UI p.", .num .source "123", .text ", p.", .num .source "125", .text "]*."],
      .rung false 10 "10 — ✓:" [.text " wide blocks at ", .val .typoWideLeadingMin 0 [.num 0, .sep ".", .num 1, .sep "–", .num 2], .text ", headlines at ", .val .typoHeadlineLeadingBand 0 [.sep "~", .num 0, .sep ".", .num 1, .sep "–", .num 2, .sep ".", .num 3], .text ", body leading in the UP band everywhere, headline gaps visibly tighter than adjacent body gaps, zero exceptions on the surface ", .source "*(source: Refactoring UI p.123, p.125; Universal Principles p.148)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface (e.g. no multi-line text). On a screen the rungs read the size + band as the body band of check (", .num .marker "4", .text ") `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI: medium; Universal Principles rates the umbrella Legibility entry high, but its high weight is carried by ", .ref .TYPE_5, .text "; noted."] } ]
  gap := [""]
}

def TYPE_3 : Rule := {
  id := .TYPE_3
  title := "Alignment follows reading and data type"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Left-align long-form text (centering only for ", .val .typoCenteredLines 0 [.sep "≤", .num 0, .sep "–", .num 1], .text "-line independent blocks — or shorten the copy); right-align numeric columns so decimals stack; justified text requires hyphenation; baseline-align mixed sizes on one line, never center-align them. A heading wraps in balanced lines, no paragraph ends on one lone word, and centred text stays short and narrow; a label looks centred in its control."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI (p.128–129). Mechanism: ragged centered wrap lines read as awkward once a block runs long."],
      .bullet [.text "Refactoring UI (p.130). Mechanism: stacked decimals turn comparison into a purely spatial scan."],
      .bullet [.text "Refactoring UI (p.130–131): justified text creates awkward gaps between words, so hyphenation should be on whenever text is justified. Mechanism: without word-breaks, lines forced to fill the measure stretch inter-word spaces."],
      .bullet [.text "Refactoring UI (p.119–120). When text is close together \"the awkward alignment becomes more obvious.\" Mechanism: eyes expect different sizes to share a baseline, not a center — center-alignment reads subtly off at tight spacing."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") Centered block ", .val .typoCenteredLines 1 [.sep "> ", .num 0], .text " lines = fail — shorten the copy or left-align. (", .num .marker "2", .text ") `text-align` on currency/quantity/percent columns must be `right`. (", .num .marker "3", .text ") `text-align: justify` without `hyphens: auto` = automatic fail. (", .num .marker "4", .text ") Rows mixing font sizes: `align-items: baseline`, not `center`; manually, the smaller text's base sits on the large text's baseline (ignoring descenders), not floating mid-height. (", .num .marker "5", .text ") Figures in tables, stats and counters use even-width (tabular) numerals, so that digits stack `[derived]`. So does every number that changes in place, with room for its next digit: tick ", .num .example "9", .text " to ", .num .example "10", .text " and ", .num .example "99", .text " to ", .num .example "100", .text ", and no neighbour moves `[derived]`. (", .num .marker "6", .text ") `[derived]` Render at ", .val .typoWrapCheckWidths 0 [.num 0, .sep ", ", .num 1, .sep " and ", .num 2, .sep "px"], .text ": a heading whose last line is one word under a long first line, or a paragraph that ends on one word, = flag (`text-wrap: balance` and `pretty`). (", .num .marker "7", .text ") A centred headline runs ", .val .typoCenteredHeadlineLines 0 [.num 0], .text " lines at most, and the page title ", .val .typoPageTitleLines 0 [.num 0], .text " lines at most at every width. A centred block is ", .val .typoCenteredBlockShare 0 [.num 0, .sep "%"], .text " of the content width or less. (", .num .marker "8", .text ") `[derived]` At each shipped size, the cap-height centre of a button or chip label sits within ", .val .typoLabelCentreOffset 0 [.num 0, .sep "px"], .text " of the control's vertical centre. The cap-height trim is set on the label, not on its flex parent. (", .num .marker "9", .text ") A long unbreakable string (a URL, an id, an email) wraps anywhere, inside a text child that can shrink, so it never pushes its row; a hard break of every word is never set on a heading or on normal prose; a badge or a label does not wrap. (", .num .marker "10", .text ") A label, an icon and an asymmetric glyph are centred by how they look, not by their box: a play triangle shifts ", .val .typoOpticalShift 0 [.num 0, .sep ".", .num 1, .sep " to ", .num 2, .sep "px"], .text " toward its point, a chevron shifts toward its point, and an asymmetric icon is fixed in its drawing; check by placing the icon in a circle."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " One centered feature blurb running long and ragged beside short siblings; a stock table left-aligning Price/Chg/Mkt Cap so decimals wander; a justified paragraph with stretched word-gaps and no hyphenation; a card header vertically centering a large title against small \"Refresh · See all\" links, the links floating slightly high. A centred four-line headline whose last line is \"today\"; a pill whose label sits 2px low; a timer whose label jitters every second."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Copy shortened to match its siblings (or the block left-aligned); numeric columns right-aligned with every decimal stacked; `hyphens: auto` added to the justified text; the header switched to `align-items: baseline` — same content, visibly resolved. Two balanced lines, left of a narrower block; the label trimmed to cap height and centred; tabular figures, so the timer holds still."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-20, RU-21 (p.118–120 \"Who to follow\" center- vs baseline-aligned; p.130 stock table; p.130–131 justification pair)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " ", .num .rung "≥2", .text " violations among {centered long-form block ", .val .typoCenteredLines 1 [.sep ">", .num 0], .text " lines, numeric column left/center-aligned, justified block without hyphenation, mixed-size row center-aligned} ", .source "*(source: Refactoring UI p.128–131, p.119–120)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " violation among the four checks ", .source "*(source: Refactoring UI p.128–131, p.119–120)*", .text "."],
      .rung false 4 "4" [.text " — zero violations, but at least one numeric column's decimals aren't fully stacked (inconsistent decimal precision) or one baseline-aligned row is off by a few px ", .source "*(source: Refactoring UI p.130, p.119–120)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " zero centered blocks ", .val .typoCenteredLines 1 [.sep ">", .num 0], .text " lines, every numeric column right-aligned with decimals stacked, every justified block has hyphenation enabled, every mixed-size row baseline-aligned ", .source "*(source: Refactoring UI p.128–131, p.119–120)*", .text ". `[derived]` No flag of checks (", .num .marker "6", .text ") to (", .num .marker "8", .text ") stands, and no figure that changes in place moves its neighbours. A long unbroken string wraps anywhere in a shrinkable child ", .source "*(source: emilkowalski/skills, jakubkrehel/skills, nextlevelbuilder/ui-ux-pro-max-skill)*", .text "."],
      .rung false 6 "6" [.text " — + centering (", .val .typoCenteredLines 1 [.sep "≤", .num 0], .text " lines) reserved only for genuinely independent short content, never sitting beside longer siblings ", .source "*(source: Refactoring UI p.128–129)*", .text "."],
      .rung false 7 "7" [.text " — + all numeric columns share consistent decimal precision so the stack is exact, not merely aligned *[derived: Refactoring UI p.", .num .source "130", .text "]*."],
      .rung false 8 "8" [.text " — + baseline alignment of mixed sizes verified across the WHOLE surface, not spot-checked on one row ", .source "*(source: Refactoring UI p.119–120)*", .text "."],
      .rung false 9 "9" [.text " — + reading-direction alignment (LTR/RTL) consistently honored with zero exceptions ", .source "*(source: Refactoring UI p.128–129)*", .text "."],
      .rung false 10 "10 — ✓:" [.text " all four checks pass everywhere, centering reserved for short independent blocks only, decimals stacked exactly, baseline alignment universal ", .source "*(source: Refactoring UI p.128–131, p.119–120)*", .text ". labels, icons and asymmetric glyphs are centred optically ", .source "*(source: jakubkrehel/make-interfaces-feel-better, pbakaus/impeccable, referodesign/refero_skill)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI splits this across two entries: alignment-direction/numeric/justify medium, baseline-alignment low (\"narrow, automatable\"); the broader medium entry governs; noted."] } ]
  gap := [""]
}

def TYPE_4 : Rule := {
  id := .TYPE_4
  title := "Measure: keep line length in a readable band"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Paragraphs at ", .val .typoLineLength 0 [.sep "~", .num 0, .sep "–", .num 1], .text " characters per line (fastest reading ", .val .typoReadingLineLength 0 [.num 0, .sep "–", .num 1], .text " per UP); cap paragraph width independently even inside wider containers — mixed widths in one section beat forced uniformity. Paragraphs are parted by a space or by a first-line indent, never by both."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI (p.114). Mechanism: outside the band, the return sweep loses the line (too wide) or the rhythm chops (too narrow)."],
      .bullet [.text "Refactoring UI (p.116). Mechanism: a paragraph sharing a section with a wider component still takes its own max-width."],
      .bullet [.text "Universal Principles (p.148): a line length of about 3 to 5 inches, roughly 10 to 12 words or 35 to 55 characters, reads fastest. Mechanism: the empirical reading-performance optimum sits narrower than the aesthetic ceiling."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count characters on a representative rendered full line: outside ", .val .typoLineLength 0 [.num 0, .sep "–", .num 1], .text " = fail (", .num .example "~120ch", .text " is the book's flagged example); ", .val .typoReadingLineLength 0 [.num 0, .sep "–", .num 1], .text " is the reading-speed optimum for long-form. Width set in em: ", .val .typoParagraphWidth 0 [.sep "~", .num 0, .sep "–", .num 1, .sep "em"], .text " (typically ", .val .typoParagraphWidthTypical 0 [.sep "~", .num 0, .sep "em"], .text "). A paragraph inheriting full container width beside a wider element (icon row, image grid) instead of its own independent `max-width` = flag. A table is no paragraph: a table row may run to ", .val .typoTableRowLength 0 [.sep "about ", .num 0], .text " characters `[derived]`. `[derived]` A paragraph that takes both a space below it and a first-line `text-indent` = fail."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A hero section sets its intro paragraph to `max-width: none`, stretching it past 100 characters to match the three-column icon row beneath — needlessly wide next to short wrapped icon labels. Indented paragraphs with 16px between them."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The paragraph gets its own `max-width: 34em`, centered above the wider row, landing in the 45–75ch band even though the container is wider. Indent only, or space only."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-20 (p.114 — the ~120ch Moby-Dick paragraph flagged too wide; p.115–116 — `max-width: none` ✗ vs `34em` ✓)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " any paragraph's representative rendered line ", .num .rung "< 35ch", .text " or ", .num .rung "> 90ch", .text " ", .source "*(source: Refactoring UI p.114 — the ~120ch flagged example)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "≥2", .text " paragraphs at ", .num .rung "76–90ch", .text " (near-miss), or ", .num .rung "≥2", .text " paragraphs inheriting full container width beside a wider sibling with no independent cap ", .source "*(source: Refactoring UI p.114, p.116)*", .text "."],
      .rung false 4 "4" [.text " — one residual defect: exactly one paragraph at ", .num .rung "76–90ch", .text ", OR one paragraph lacking its own `max-width` beside a wider element, OR width capped in fixed px rather than em/ch ", .source "*(source: Refactoring UI p.114–116)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " every paragraph's representative line sits at ", .val .typoLineLength 0 [.num 0, .sep "–", .num 1, .sep "ch"], .text ", width capped in em (", .val .typoParagraphWidth 0 [.sep "~", .num 0, .sep "–", .num 1, .sep "em"], .text ") or equivalent, every paragraph in a mixed-width section carries its own `max-width` ", .source "*(source: Refactoring UI p.114–116)*", .text ". `[derived]` No paragraph takes both a space and a first-line indent."],
      .rung false 6 "6" [.text " — + on surfaces whose primary job is sustained reading, the measure sits within the ", .val .typoReadingLineLength 0 [.num 0, .sep "–", .num 1, .sep "ch"], .text " reading-speed optimum ", .source "*(source: Universal Principles p.148)*", .text "."],
      .rung false 7 "7" [.text " — + the width-capping mechanism is applied consistently (same em/ch-based logic reused across paragraphs, not case-by-case) *[derived: Refactoring UI p.", .num .source "114–116", .text "]*."],
      .rung false 8 "8" [.text " — + band compliance verified against the actual RENDERED output across breakpoints, not just the authored CSS value *[derived]*."],
      .rung false 9 "9" [.text " — + paragraph widths are intentionally varied by component type (body paragraph vs caption vs list item) rather than forced to one uniform width ", .source "*(source: Refactoring UI p.116)*", .text "."],
      .rung false 10 "10 — ✓:" [.text " full band+mechanism compliance everywhere, UP optimum met wherever reading is the primary job, mixed-width independence total, zero exceptions ", .source "*(source: Refactoring UI p.114–116; Universal Principles p.148)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no paragraph text on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Refactoring UI: medium (\"core readability metric wherever there's paragraph copy\"); Universal Principles' high applies to the composite Legibility bundle (carried by ", .ref .TYPE_5, .text "); noted."] } ]
  gap := [""]
}

def TYPE_5 : Rule := {
  id := .TYPE_5
  title := "Legibility floors are objective"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " Data-bearing text takes adequate size, real contrast, flat backgrounds, and correct leading; undersized or low-contrast type on working surfaces harms comprehension regardless of elegance. Prose on a reading or showcase page sits at ", .val .typoProseMinSize 0 [.num 0, .sep "px"], .text " or more."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles (p.148). Mechanism: these are measured reading-performance thresholds, not stylistic preferences."],
      .bullet [.text "Universal Principles (p.148, note 4). Mechanism: passing the numeric contrast threshold does not guarantee legibility — rendering context (inverse text, textured grounds) can still defeat it."],
      .bullet [.text "Universal Principles (p.148): leading = type size + 1 to 4pt; background a flat, non-patterned fill. Designing Interfaces Ch.5 (pp.260–279) treats typography/readability floors as objective craft prerequisites — the repetition of a constrained visual system, not any single nice element, is what reads as designed."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Body/data size ", .val .typoBodySizePt 0 [.sep "≥ ", .num 0, .sep "pt"], .text "-equivalent (larger for low-res/senior audiences) and ≥ the platform floor. On an app screen that floor is ", .val .typoTextFloor 0 [.num 0, .sep "px"], .text " `[derived]`: no label, meta line or badge sits below it. Contrast ", .val .typoReadingContrast 0 [.sep "≥ ", .num 0, .sep "%"], .text " for long-form reading performance (in addition to ", .ref .COLOR_6, .text "'s WCAG check — the two are separate thresholds). Background behind text: flat, non-patterned. Leading within size + ", .val .typoLeadingOverSize 0 [.num 0, .sep "–", .num 1, .sep "pt"], .text " for print; on a screen the body band of ", .ref .TYPE_2, .text " holds in its place `[derived]`. Secondary/muted text still passes the floors. Measure against the app's OWN scale for consistency. `[derived]` A page whose main content is prose sets its computed body size at ", .val .typoProseMinSize 0 [.num 0, .sep "px"], .text " or more; under it = fail. A dense app screen keeps the floors of ", .ref .TYPE_1, .text ". Type size band `[derived]`: the default \"Standard\" band holds the floors above. The \"Compact\" band lets meta on a phone sit at ", .val .typoCompactMetaFloor 0 [.num 0, .sep "px"], .text " when it holds ", .val .colorTextContrastNormal 0 [.num 0, .sep ".", .num 1, .sep ":", .num 2], .text " at weight ", .val .typoCompactMetaWeight 0 [.num 0], .text " or more; body stays at ", .val .typoCompactBodyMin 0 [.num 0, .sep "px"], .text " or more. The \"Reading\" band sets body at ", .val .typoProseMinSize 0 [.num 0, .sep "px"], .text " or more."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " 11px grey-on-grey metadata carrying decision-relevant values; white body copy over a subtly textured gradient at ~110 characters per line — the contrast number passes while texture and measure independently degrade legibility. A blog post at 14px in grey."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Data text on-scale and on-contrast over a flat fill, column constrained to ~60–65 characters; texture reserved for non-text regions. The blog post at 17px in the ink."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (measured checks; UP p.149 comparison grid available — serif vs sans, justified vs ragged, monospaced vs proportional)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " ", .num .rung "≥2", .text " violations combined across {size floor, contrast floor, flat ground, leading floor, on-scale sizing} ", .source "*(source: Universal Principles p.148)*", .text "."],
      .rung false 2 "2" [.text " — exactly ", .num .rung "1", .text " violation among the five checks ", .source "*(source: Universal Principles p.148)*", .text "."],
      .rung false 4 "4" [.text " — zero violations, but the passing values sit right at the floor with no margin (e.g. exactly ", .num .example "9pt", .text "-equivalent, exactly ", .num .example "70%", .text " contrast) — fragile compliance *[derived: Universal Principles p.", .num .source "148", .text " \"optimal\" band]*."],
      .rung false 5 "5 — THRESHOLD:" [.text " zero violations across all five checks — size ", .val .typoBodySizePt 0 [.sep "≥", .num 0, .sep "pt"], .text "-equivalent and ≥ platform floor (incl. muted/secondary text), contrast ", .val .typoReadingContrast 0 [.sep "≥", .num 0, .sep "%"], .text ", flat non-patterned ground, leading within size+", .val .typoLeadingOverSize 0 [.num 0, .sep "–", .num 1, .sep "pt"], .text ", every size on the app's own scale ", .source "*(source: Universal Principles p.148)*", .text "."],
      .rung false 6 "6" [.text " — + size and contrast sit comfortably ABOVE the floor, not merely passing at the edge *[derived: Universal Principles p.", .num .source "148", .text " note ", .num .source "4", .text "]*."],
      .rung false 7 "7" [.text " — + inverse/high-contrast text checked for visual \"bleed\" against textured or bright grounds even where the numeric contrast value passes ", .source "*(source: Universal Principles p.148, note 4)*", .text "."],
      .rung false 8 "8" [.text " — + secondary/muted text independently re-verified against every floor, never assumed exempt ", .source "*(source: Universal Principles p.148)*", .text "."],
      .rung false 9 "9" [.text " — + all five floors verified across the FULL surface, not a sampled subset *[derived]*."],
      .rung false 10 "10 — ✓:" [.text " all floors cleared with margin everywhere, zero bleed risk, muted text included, universal on-scale sizing, zero exceptions ", .source "*(source: Universal Principles p.148)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no data-bearing text on the surface. A type size band that the design record picks replaces the default floors in every rung `[derived]`. On a screen the rungs read the leading band as the body band of ", .ref .TYPE_2, .text " `[derived]`."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " high (3) — Universal Principles: high (measured reading-performance thresholds; Legibility is the umbrella entry, whose composite high weight lands here)."] } ]
  gap := [""]
}

def TYPE_6 : Rule := {
  id := .TYPE_6
  title := "Link styling budget"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " In link-dense contexts, not every link takes the loud treatment: primary content links carry weight/darker color; genuinely ancillary links may reveal affordance on hover only — balanced against ", .ref .AFFORD_2, .text " (something must still signal interactivity where discovery matters, and hover doesn't exist on touch)."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Refactoring UI (p.126): standard blue/underlined styling matters in prose, but where nearly everything is a link, the standard link style overwhelms the paragraph. Mechanism: link emphasis is proportional to link density — when everything shouts, nothing is emphasized."],
      .bullet [.text "Refactoring UI (p.127). Mechanism: a demotion ladder — weight/darkening for primary, hover-only for secondary."],
      .bullet [.text "Don't Make Me Think (p.187). Mechanism: any hover-only affordance silently disappears on touch and needs a visible-at-rest or tap equivalent."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Count link-styled elements in one view: ", .val .typoLoudLinksMax 0 [.sep ">", .num 0], .text " elements all in the traditional blue/underline treatment = overload — demote per the ladder (primary → weight/darker color; secondary → hover-only). Audit every hover-only link: on touch surfaces it must remain discoverable via position/context, an always-visible cue, or a tap equivalent — any hover-only behavior with no touch equivalent fails. The ladder is for a link that stands alone `[derived]` (a title in a grid, an item of a list, a credit line): a text action inside running text keeps its underline at rest (", .ref .AFFORD_2, .text ")."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A video-thumbnail grid rendering every title in blue underline — four cards, four blue titles, all shouting equally though none is more clickable than the others."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Titles as plain dark, slightly bold text — still clearly each card's click target by position; a rare credit-line link carries no distinction at rest and underlines on hover, with an always-visible treatment on touch viewports."] },
    { kind := .crop, label := "Crop.",
      head := [.text " RU-21 (p.126–127 — all-blue grid ✗ vs weight-only titles ✓ vs hover-only secondary link)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " ", .num .rung ">6", .text " loud (blue/underline) link elements in one view, OR ", .num .rung "≥2", .text " hover-only links with no touch equivalent ", .source "*(source: Refactoring UI p.126–127; Don't Make Me Think p.187)*", .text "."],
      .rung false 2 "2" [.text " — ", .num .rung "5–6", .text " loud-link elements in one view, or links demoted but into one uniform treatment with no primary/secondary grading ", .source "*(source: Refactoring UI p.126–127)*", .text "."],
      .rung false 4 "4" [.text " — ", .val .typoLoudLinksMax 0 [.sep "≤", .num 0], .text " loud links (count threshold met) but exactly one hover-only link lacks a touch equivalent, or the demotion ladder shows only a single tier ", .source "*(source: Refactoring UI p.127; Don't Make Me Think p.187)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " ", .val .typoLoudLinksMax 0 [.sep "≤", .num 0], .text " loud-treatment link elements per view, two distinct demotion tiers present (primary = weight/darker color, ancillary = hover-only/rest-quiet), every hover-only link has a touch equivalent, every primary link recognizable at rest ", .source "*(source: Refactoring UI p.126–127; Don't Make Me Think p.187)*", .text "."],
      .rung false 6 "6" [.text " — + ancillary links are consistently hover-only/rest-quiet across the WHOLE surface, not just the audited view *[derived]*."],
      .rung false 7 "7" [.text " — + touch equivalents verified via actual tap-target behavior, not merely assumed present ", .source "*(source: Don't Make Me Think p.187)*", .text "."],
      .rung false 8 "8" [.text " — + the primary/secondary tiering rule is documented as a reusable pattern, not decided ad hoc per screen *[derived]*."],
      .rung false 9 "9" [.text " — + link density itself is minimized where feasible (fewer, better-targeted links) rather than relying on demoted styling alone *[derived: Refactoring UI p.", .num .source "126", .text " mechanism]*."],
      .rung false 10 "10 — ✓:" [.text " link-dense views never overload with the loud treatment, the demotion ladder applies consistently, zero touch-discoverability regressions anywhere ", .source "*(source: Refactoring UI p.126–127; Don't Make Me Think p.187)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if the view is not link-dense (", .val .typoLinkDenseMax 0 [.sep "≤", .num 0], .text " links total)."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Don't Make Me Think: med (no-hover compensation, \"critical when a touch surface ships\"); Refactoring UI: low-med (\"matters specifically in link-dense contexts\"); majority med, noted."] } ]
  gap := [""]
}

def TYPE_7 : Rule := {
  id := .TYPE_7
  title := "Readability is about language, not rendering"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " User-facing prose is simple, active-voice, jargon-light — matched to the audience's level, without over-simplifying away precision."] },
    { kind := .grounding, label := "Grounding.",
      lines := [
      .bullet [.text "Universal Principles (p.198). Mechanism: readability is a property of the language itself, distinct from legibility (rendering clarity)."],
      .bullet [.text "Universal Principles (p.198). And: \"do not write for the formula\" — readability formulas are only rough guides and should not outweigh other considerations. Mechanism: the target is a MATCH to the audience's level, not a minimum — dumbing down technical copy destroys the precision its audience needs."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " Run the copy through a readability formula (the book cites Fry's Graph: average sentence count and syllable count per ", .val .typoSampleWords 0 [.num 0], .text "-word sample) and compare the estimated grade level against the intended audience's reading level — pass = match, not \"as low as possible.\" Technical audiences get precise technical copy; consumer surfaces get plain prose. See copy-and-language.md."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A developer-facing API error reading \"Oopsie! Something went a lil wonky, sorry!\" — a childish register that obscures the technical meaning the developer needs."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " Request failed: missing required field `apiKey`. See docs/auth for setup. — plain, active-voice, AND precise for its actual audience."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none (UP p.199 — Fry's Readability Graph, college-level vs 4th-grade passages on the same content)."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " estimated grade level of a ", .val .typoSampleWords 0 [.num 0], .text "-word sample more than ", .num .rung "±2", .text " grades from the intended audience (either direction), OR any system/error message in childish or filler register in place of the actionable fact ", .source "*(source: Universal Principles p.198; example p.129-style \"Oopsie, went a lil wonky\")*", .text "."],
      .rung false 2 "2" [.text " — grade level within ", .num .rung "±2", .text " grades but not ", .val .typoGradeTolerance 0 [.sep "±", .num 0], .text ", or ", .num .rung "<60%", .text " of sampled sentences active-voice ", .source "*(source: Universal Principles p.198)*", .text "."],
      .rung false 4 "4" [.text " — one residual defect: grade level within ", .val .typoGradeTolerance 0 [.sep "±", .num 0], .text " but active voice only ", .num .rung "60–79%", .text ", or exactly one register mismatch ", .source "*(source: Universal Principles p.198)*", .text "."],
      .rung false 5 "5 — THRESHOLD:" [.text " grade level within ", .val .typoGradeTolerance 0 [.sep "±", .num 0], .text " of the intended audience, ", .val .typoActiveVoiceMin 0 [.sep "≥", .num 0, .sep "%"], .text " active voice in the sampled passage, zero register mismatches, no childish/filler system messages ", .source "*(source: Universal Principles p.198)*", .text "."],
      .rung false 6 "6" [.text " — + technical precision is preserved for technical audiences even where sentence structure is simplified — no meaning lost to the simplification ", .source "*(source: Universal Principles p.198 \"do not write for the formula\")*", .text "."],
      .rung false 7 "7" [.text " — + the readability-formula check is run on multiple samples across the surface, not one passage *[derived]*."],
      .rung false 8 "8" [.text " — + register stays consistent across ALL user-facing prose classes (errors, empty states, tooltips), not just primary copy *[derived]*."],
      .rung false 9 "9" [.text " — + the match is corroborated by actual audience feedback/testing, not the formula alone ", .source "*(source: Universal Principles p.198 — formulas are \"primitive guides\")*", .text "."],
      .rung false 10 "10 — ✓:" [.text " grade-level match precise and audience-verified, near-", .num .rung "100%", .text " active voice, zero register mismatches, technical precision retained, consistent across the whole surface ", .source "*(source: Universal Principles p.198)*", .text "."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if the surface carries no user-facing prose."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — Universal Principles: med (formulas are \"primitive guides\"; the target is a match, not a minimum)."] } ]
  gap := [""]
}

def TYPE_8 : Rule := {
  id := .TYPE_8
  title := "A typeface is chosen: the default faces need a reason [derived]"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " The typeface is a decision of the look. One default sans at one weight for everything is nobody's decision: the family is named by the brand or the picked look, weights carry roles, and type is never dressed up: no monospace as a \"technical\" costume, no gradient-filled text (the one case apart is the shimmer of a working label: ", .ref .CRAFT_5, .text "), and a title is set in one face, one style and one colour, whatever the lock says: no italic or serif word beside the plain face, and no second colour. A face is chosen for what it does for this reader, never for the subject alone, and a display face stays at display sizes."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived — no book states it; feedback from the person who picked the look named it, and two quotes of this file entail it:"],
      lines := [
      .bullet [.text "About Face, quoted under ", .ref .TYPE_1, .text ", Ch17, p.423 Mechanism: a face that was never chosen has no reason; the reader recognises the default of the tool that made the screen."],
      .bullet [.text "About Face, quoted under ", .ref .TYPE_1, .text ", Ch17, p.423 Mechanism: restraint is the rule, and inside it the weights must still do work: one weight throughout removes the roles that ", .ref .TYPE_1, .text " rung 8 asks each difference to carry."],
      .bullet [.text "Convergence: a system stack or one workhorse family is in order as the body face of an app. What fails is the unchosen default: the same face on every generated product, at one weight, with a costume where a role was needed."],
      .bullet [.text "Derived from a reviewer's verdict on a banner: an italic word beside the plain face, a dot beside a label and a second colour in one title read as a default look. Mechanism: a mixed title is the mark of a generated page in every style, so no lock opens it."] ] },
    { kind := .test, label := "Objective test.",
      head := [.text " (", .num .marker "1", .text ") The design lock names the family and where it comes from (the brand record, or the picked look): a face of the default set (e.g. Inter, Roboto, Open Sans, Lato, Montserrat, Poppins; the serifs Fraunces, Playfair Display, Cormorant, Lora, Crimson, Newsreader, DM Serif, Recoleta; Syne, Space Grotesk, Space Mono, IBM Plex, DM Sans, Outfit, Plus Jakarta Sans, Instrument Sans, Geist, Mona Sans, Arial, Helvetica; the bare system stack on a showcase page) with no such line = flag. The line names what the face does for this reader: the subject alone is no reason, and a line of the form \"serif because books\" or \"mono because tech\" = flag. (", .num .marker "2", .text ") Count the weights in use: one weight throughout = fail; two or three, each with a role, = pass. (", .num .marker "3", .text ") Monospace appears only on code, identifiers and aligned figures. (", .num .marker "4", .text ") No text is filled with a gradient; the one case apart is the moving shimmer of a working label while its job runs (", .ref .CRAFT_5, .text "). (", .num .marker "5", .text ") A title is set in one face, one style and one colour, whatever the lock says. An italic or serif word beside the plain face inside one title = fail; a title in two colours = fail. Emphasis inside a title is never a second colour, a coloured band behind words or a switch of face. Outside titles, italic and emphasis follow the picked look. (", .num .marker "6", .text ") Details: curly quotes, a real ellipsis, a price never split from its unit. (", .num .marker "7", .text ") A display face appears only at display sizes, from ", .val .typoDisplaySize 1 [.num 0, .sep "px"], .text " on desktop and ", .val .typoDisplayMinPhone 0 [.num 0, .sep "px"], .text " on a phone (the showcase type scale of ", .ref .TYPE_1, .text "), never in a label, a button or a cell. (", .num .marker "8", .text ") A non-Latin script uses a family drawn for it, loaded and named in the lock; a system fallback = flag. (", .num .marker "9", .text ") Smoothing of fonts is switched to antialiased once, at the root, and no component sets it. A polish rule never overrides the typeface that the look or the brand names, and never adds a paid face only to pass a check."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " Inter at 400 for titles, labels, figures and body alike; a mono face on every label to look \"technical\"; a headline filled with a purple gradient; one italic serif word in the page title. A banner title \"Your money, beautifully sorted\" with \"beautifully\" in a violet italic. Space Grotesk \"because it is a tech product\", also on the buttons."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " The brand's own family, or the family the person picked on a rendered direction: 600 for titles, 500 for labels and figures, 400 for body; mono only for an order number. The same banner title in one face, one weight and one colour. A face named for its narrow figures that fit the table, with the display face on the hero only."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " one default face at one weight for everything, AND a costume (monospace as decoration, gradient text, or an italic or serif word or a second colour inside a title) `[derived]`."],
      .rung false 2 "2" [.text " — one default face at one weight for everything, no costume `[derived]`."],
      .rung false 4 "4" [.text " — weights carry roles, but the family is a default that neither the brand record nor the lock names, or one costume remains `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " the family is named by the brand record or the design lock; ", .val .typoFontWeightCount 0 [.num 0, .sep " to ", .num 1], .text " weights in use, each with a role; no monospace costume, no gradient text (the shimmer of ", .ref .CRAFT_5, .text " apart), every title in one face, one style and one colour ", .source "*(source: About Face p.423 \"there for a reason\")*", .text " `[derived]`."],
      .rung false 6 "6" [.text " — + monospace appears only on code, identifiers and aligned figures `[derived]`. A display face stands only at display sizes, and every non-Latin script has its own named family `[derived]`."],
      .rung false 7 "7" [.text " — + every weight difference maps to one role across the screen (the check of ", .ref .TYPE_1, .text " rung ", .num .marker "8", .text ") ", .source "*(source: About Face p.423)*", .text " `[derived]`."],
      .rung false 8 "8" [.text " — + typographic details hold: curly quotes, a real ellipsis, a price never split from its unit `[derived]`. font smoothing is set once on the root ", .source "*(source: jakubkrehel/make-interfaces-feel-better, jakubkrehel/skills, raphaelsalaja/userinterface-wiki)*", .text "."],
      .rung false 9 "9" [.text " — + the same family and the same weight roles on every screen of the app (", .ref .XCON_1, .text ") `[derived]`."],
      .rung false 10 "10 — ✓:" [.text " with the name hidden, the type alone reads as this product's: a chosen family, weights with roles, zero costume anywhere on the surface `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."] ] },
    { kind := .weight, label := "Weight.",
      head := [.text " med (2) — derived principle with no direct expert weight line; seeded by ", .ref .TYPE_1, .text " (high)."] } ]
  gap := [""]
}

def TYPE_9 : Rule := {
  id := .TYPE_9
  title := "Distinct face pairs"
  sections := [
    { kind := .rule, label := "Rule.",
      head := [.text " When two faces are used, they are clearly distinct in structure, for example a serif for headlines above a sans for text, and close in x-height so the letters feel proportional side by side. Two near-twins, two serifs or two almost identical sans faces, read as a mistake."] },
    { kind := .grounding, label := "Grounding.",
      head := [.text " Derived: no book states it; three outside sources state it (anthropics/skills, jakubkrehel/skills, referodesign/refero_skill). `[derived]` Mechanism: a small difference between two faces looks like an error of the page, a large one looks chosen; a mismatch of x-height makes one face look smaller at the same size."] },
    { kind := .test, label := "Objective test.",
      head := [.text " (a) For each pair of faces on the surface, name the structure of each (serif, sans, mono, display): two of the same structure and a similar look = flag. (b) Set both faces at one size on one line: their lowercase letters stand at a similar height; one visibly smaller = flag. The count of faces stays within ", .ref .TYPE_1, .text ". Not measured on graded screens: every graded version uses one face only."] },
    { kind := .wrong, label := "✗ WRONG.",
      head := [.text " A headline in one humanist sans and a body in another that differs by a few details."] },
    { kind := .right, label := "✓ RIGHT.",
      head := [.text " A serif headline over a sans body, their x-heights close."] },
    { kind := .crop, label := "Crop.",
      head := [.text " none."] },
    { kind := .score, label := "Score — grounded ladder (0→10).",
      lines := [
      .rung false 0 "0 — ✗:" [.text " two near-identical faces share one screen `[derived]`."],
      .rung false 5 "5 — THRESHOLD:" [.text " each pair differs in structure `[derived]`."],
      .rung false 10 "10 — ✓" [.text " + the pair also shares a close x-height, checked at one size on one line `[derived]`."],
      .plain [.text "Score = highest rung whose condition AND every rung below it hold. N/A if no instances on the surface."]] },
    { kind := .weight, label := "Weight.",
      head := [.text " low (1): derived from outside sources; a pair that is almost the same wastes the second face."] } ]
  gap := [""]
}

def doc : Doc := {
  file := "typography-systems.md"
  blocks := [prose1, .rule TYPE_1, .rule TYPE_2, .rule TYPE_3, .rule TYPE_4, .rule TYPE_5, .rule TYPE_6, .rule TYPE_7, .rule TYPE_8, .rule TYPE_9] }

end DesignRules.Lib.TypographySystems
